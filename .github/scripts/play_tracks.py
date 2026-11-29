#!/usr/bin/env python3
"""Outils Google Play pour H-BIBLE (utilisés par release_playstore.yml).

Commandes :
  status                         état de toutes les pistes (résumé GitHub)
  max_code                       plus grand versionCode connu de Google Play
  rollout --track T --fraction F augmente le déploiement progressif (F=1 -> 100 %)
  halt --track T                 arrête le déploiement progressif en cours
  promote --from A --to B ...    promeut la dernière version d'une piste vers une autre

Ajouter --dry-run pour simuler (la modification n'est pas enregistrée).
Variables : PLAY_STORE_JSON (clé du compte de service), PACKAGE_NAME.
"""
import argparse
import json
import os
import sys

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

PKG = os.environ.get("PACKAGE_NAME", "com.h.h_bible")
SCOPES = ["https://www.googleapis.com/auth/androidpublisher"]
SUMMARY = os.environ.get("GITHUB_STEP_SUMMARY")
ORDER = ["internal", "alpha", "beta", "production"]


def die(msg):
    print(f"::error::{msg}", file=sys.stderr)
    sys.exit(1)


def log(msg):
    # stderr : stdout est réservé au résultat de max_code
    print(msg, file=sys.stderr)


def summary(text):
    if SUMMARY:
        with open(SUMMARY, "a", encoding="utf-8") as f:
            f.write(text + "\n")


def service():
    raw = os.environ.get("PLAY_STORE_JSON")
    if not raw:
        die("PLAY_STORE_JSON est absent.")
    try:
        info = json.loads(raw)
    except ValueError:
        die("PLAY_STORE_JSON n'est pas un JSON valide.")
    creds = service_account.Credentials.from_service_account_info(info, scopes=SCOPES)
    return build("androidpublisher", "v3", credentials=creds, cache_discovery=False)


def new_edit(svc):
    return svc.edits().insert(packageName=PKG, body={}).execute()["id"]


def drop_edit(svc, eid):
    try:
        svc.edits().delete(packageName=PKG, editId=eid).execute()
    except HttpError:
        pass


def finish(svc, eid, dry):
    if dry:
        drop_edit(svc, eid)
        log("🧪 Simulation : aucune modification enregistrée.")
        summary("> 🧪 **Simulation** : rien n'a été modifié sur Google Play.")
    else:
        svc.edits().commit(packageName=PKG, editId=eid).execute()
        log("✅ Modification enregistrée sur Google Play.")


def all_tracks(svc, eid):
    res = svc.edits().tracks().list(packageName=PKG, editId=eid).execute()
    return res.get("tracks", [])


def get_track(svc, eid, name):
    try:
        return svc.edits().tracks().get(packageName=PKG, editId=eid, track=name).execute()
    except HttpError as e:
        if e.resp.status == 404:
            die(f"La piste « {name} » n'existe pas ou est vide.")
        raise


def top_code(release):
    return max(int(c) for c in release.get("versionCodes", ["0"]))


def find_release(track, statuses):
    cands = [r for r in track.get("releases", []) if r.get("status") in statuses]
    return max(cands, key=top_code) if cands else None


def fmt_release(r):
    codes = ", ".join(r.get("versionCodes", [])) or "—"
    frac = r.get("userFraction")
    pct = f"{round(frac * 100, 2):g} %" if frac else "—"
    return r.get("name") or "—", r.get("status", "?"), codes, pct


def cmd_status(svc, a):
    eid = new_edit(svc)
    try:
        tracks = all_tracks(svc, eid)
    finally:
        drop_edit(svc, eid)
    tracks.sort(key=lambda t: ORDER.index(t["track"]) if t["track"] in ORDER else 99)
    icons = {"completed": "✅", "inProgress": "🚦", "draft": "📝", "halted": "⛔"}
    lines = [f"### 📱 État de Google Play — `{PKG}`", "",
             "| Piste | Version | Statut | Déploiement | versionCode |",
             "|---|---|---|---|---|"]
    if not tracks:
        lines.append("| — | aucune version | | | |")
    for t in tracks:
        for r in t.get("releases", []):
            name, status, codes, pct = fmt_release(r)
            lines.append(f"| **{t['track']}** | {name} | {icons.get(status, '')} {status} | {pct} | {codes} |")
    text = "\n".join(lines)
    log(text)
    summary(text + "\n")


def cmd_max_code(svc, a):
    eid = new_edit(svc)
    codes = [0]
    try:
        for t in all_tracks(svc, eid):
            for r in t.get("releases", []):
                codes += [int(c) for c in r.get("versionCodes", [])]
        for key, call in (("bundles", svc.edits().bundles()), ("apks", svc.edits().apks())):
            try:
                res = call.list(packageName=PKG, editId=eid).execute()
                codes += [int(x["versionCode"]) for x in res.get(key, [])]
            except HttpError:
                pass
    finally:
        drop_edit(svc, eid)
    print(max(codes))


def cmd_rollout(svc, a):
    eid = new_edit(svc)
    track = get_track(svc, eid, a.track)
    rel = find_release(track, ("inProgress",))
    if not rel:
        drop_edit(svc, eid)
        die(f"Aucun déploiement progressif en cours sur « {a.track} ».")
    before = fmt_release(rel)[3]
    if a.fraction >= 1:
        rel["status"] = "completed"
        rel.pop("userFraction", None)
        after = "100 %"
    else:
        rel["userFraction"] = a.fraction
        after = f"{round(a.fraction * 100, 2):g} %"
    svc.edits().tracks().update(packageName=PKG, editId=eid, track=a.track, body=track).execute()
    finish(svc, eid, a.dry_run)
    msg = f"🚦 **{a.track}** · version {rel.get('name') or ', '.join(rel['versionCodes'])} : {before} → **{after}**"
    log(msg)
    summary(msg)


def cmd_halt(svc, a):
    eid = new_edit(svc)
    track = get_track(svc, eid, a.track)
    rel = find_release(track, ("inProgress",))
    if not rel:
        drop_edit(svc, eid)
        die(f"Aucun déploiement en cours à arrêter sur « {a.track} ».")
    rel["status"] = "halted"
    svc.edits().tracks().update(packageName=PKG, editId=eid, track=a.track, body=track).execute()
    finish(svc, eid, a.dry_run)
    msg = f"⛔ Déploiement **arrêté** sur **{a.track}** (version {rel.get('name') or ', '.join(rel['versionCodes'])})."
    log(msg)
    summary(msg)


def cmd_promote(svc, a):
    eid = new_edit(svc)
    src_track = get_track(svc, eid, a.src)
    src = find_release(src_track, ("completed", "inProgress"))
    if not src:
        drop_edit(svc, eid)
        die(f"Aucune version publiée sur « {a.src} » à promouvoir.")
    rel = {
        "name": src.get("name"),
        "versionCodes": src["versionCodes"],
        "status": a.status,
        "releaseNotes": src.get("releaseNotes"),
        "inAppUpdatePriority": src.get("inAppUpdatePriority"),
    }
    if a.status == "inProgress":
        rel["userFraction"] = a.fraction
    rel = {k: v for k, v in rel.items() if v not in (None, [])}
    svc.edits().tracks().update(
        packageName=PKG, editId=eid, track=a.dst,
        body={"track": a.dst, "releases": [rel]},
    ).execute()
    finish(svc, eid, a.dry_run)
    pct = f" ({round(a.fraction * 100, 2):g} %)" if a.status == "inProgress" else ""
    msg = (f"🚀 Version **{src.get('name') or ', '.join(src['versionCodes'])}** "
           f"promue de **{a.src}** vers **{a.dst}** — statut {a.status}{pct}")
    log(msg)
    summary(msg)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("max_code")
    r = sub.add_parser("rollout")
    r.add_argument("--track", required=True)
    r.add_argument("--fraction", type=float, required=True)
    r.add_argument("--dry-run", action="store_true")
    h = sub.add_parser("halt")
    h.add_argument("--track", required=True)
    h.add_argument("--dry-run", action="store_true")
    m = sub.add_parser("promote")
    m.add_argument("--from", dest="src", required=True)
    m.add_argument("--to", dest="dst", required=True)
    m.add_argument("--status", default="completed", choices=["completed", "inProgress"])
    m.add_argument("--fraction", type=float, default=1.0)
    m.add_argument("--dry-run", action="store_true")
    a = p.parse_args()

    svc = service()
    fn = {"status": cmd_status, "max_code": cmd_max_code, "rollout": cmd_rollout,
          "halt": cmd_halt, "promote": cmd_promote}[a.cmd]
    try:
        fn(svc, a)
    except HttpError as e:
        try:
            detail = json.loads(e.content.decode("utf-8"))["error"]["message"]
        except Exception:
            detail = str(e)
        die(f"Google Play a refusé l'opération : {detail}")


if __name__ == "__main__":
    main()
