#!/usr/bin/env python3
"""Outil de gestion des versions Google Play pour H-BIBLE."""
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


def die(msg):
    print(f"::error::{msg}", file=sys.stderr)
    sys.exit(1)


def log(msg):
    print(msg, file=sys.stderr)


def summary(text):
    if SUMMARY:
        with open(SUMMARY, "a", encoding="utf-8") as f:
            f.write(text + "\n")


def service():
    raw = os.environ.get("PLAY_STORE_JSON")
    if not raw:
        die("La clé secrète PLAY_STORE_JSON est absente.")
    try:
        info = json.loads(raw)
    except ValueError:
        die("La clé secrète PLAY_STORE_JSON n'est pas un JSON valide.")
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
        log("🧪 Mode simulation : aucune modification n'a été enregistrée sur Google Play.")
        summary("> 🧪 **Mode simulation** : aucune modification n'a été enregistrée sur Google Play.")
    else:
        svc.edits().commit(packageName=PKG, editId=eid).execute()
        log("✅ Modification enregistrée avec succès sur Google Play.")


def get_track(svc, eid, name, required=True):
    try:
        return svc.edits().tracks().get(packageName=PKG, editId=eid, track=name).execute()
    except HttpError as e:
        if e.resp.status == 404:
            if required:
                die(f"La piste « {name} » n'existe pas ou est vide.")
            return {"track": name, "releases": []}
        raise


def top_code(release):
    codes = [int(c) for c in release.get("versionCodes", [])]
    return max(codes) if codes else 0


def cmd_list(svc, a):
    eid = new_edit(svc)
    try:
        internal = get_track(svc, eid, "internal", required=False)
        prod = get_track(svc, eid, "production", required=False)
    finally:
        drop_edit(svc, eid)

    rels = sorted(internal.get("releases", []), key=top_code, reverse=True)[:5]

    lines = [
        f"### 📋 Les 5 dernières versions sur `internal` — `{PKG}`",
        "",
        "| N° | Code de version (`versionCode`) | Nom de version | État |",
        "|---|---|---|---|",
    ]
    if not rels:
        lines.append("| — | Aucune version trouvée sur `internal` | — | — |")
    else:
        for idx, r in enumerate(rels, start=1):
            codes = ", ".join(r.get("versionCodes", [])) or "—"
            name = r.get("name") or "—"
            status = r.get("status", "?")
            lines.append(f"| #{idx} | **`{codes}`** | {name} | `{status}` |")

    lines += ["", "### 🌍 État actuel de la piste `production`", ""]
    prod_rels = prod.get("releases", [])
    if not prod_rels:
        lines.append("_Aucune version n'est actuellement en production._")
    else:
        lines += [
            "| Code de version (`versionCode`) | Nom de version | État | Déploiement |",
            "|---|---|---|---|",
        ]
        for r in prod_rels:
            codes = ", ".join(r.get("versionCodes", [])) or "—"
            name = r.get("name") or "—"
            status = r.get("status", "?")
            frac = r.get("userFraction")
            pct = f"{round(frac * 100, 2):g} %" if frac else ("100 %" if status == "completed" else "—")
            lines.append(f"| **`{codes}`** | {name} | `{status}` | {pct} |")

    text = "\n".join(lines)
    log(text)
    summary(text + "\n")


def cmd_max_code(svc, a):
    eid = new_edit(svc)
    codes = [0]
    try:
        res = svc.edits().tracks().list(packageName=PKG, editId=eid).execute()
        for t in res.get("tracks", []):
            for r in t.get("releases", []):
                codes += [int(c) for c in r.get("versionCodes", [])]
        for key, call in (("bundles", svc.edits().bundles()), ("apks", svc.edits().apks())):
            try:
                r_list = call.list(packageName=PKG, editId=eid).execute()
                codes += [int(x["versionCode"]) for x in r_list.get(key, [])]
            except HttpError:
                pass
    finally:
        drop_edit(svc, eid)
    print(max(codes))


def cmd_promote(svc, a):
    eid = new_edit(svc)
    src_track = get_track(svc, eid, a.src)
    rels = sorted(src_track.get("releases", []), key=top_code, reverse=True)

    if a.code is not None:
        code_str = str(a.code)
        matches = [r for r in rels if code_str in r.get("versionCodes", [])]
        src = matches[0] if matches else None
    else:
        src = rels[0] if rels else None

    if not src:
        drop_edit(svc, eid)
        cible = f" avec le code de version {a.code}" if a.code else ""
        die(f"Aucune version trouvée sur la piste « {a.src} »{cible}.")

    codes_to_move = [str(a.code)] if a.code else list(src["versionCodes"])

    if a.notes and a.notes.strip():
        release_notes = [{"language": "fr-FR", "text": a.notes.strip()[:500]}]
    else:
        release_notes = src.get("releaseNotes")

    new_rel = {
        "name": src.get("name"),
        "versionCodes": codes_to_move,
        "status": a.status,
        "releaseNotes": release_notes,
        "inAppUpdatePriority": a.priority,
    }
    if a.status == "inProgress":
        new_rel["userFraction"] = a.fraction

    new_rel = {k: v for k, v in new_rel.items() if v not in (None, [])}

    dst_track = get_track(svc, eid, a.dst, required=False)
    existing_rels = []
    for r in dst_track.get("releases", []):
        # Évite d'avoir le même versionCode en double
        if set(r.get("versionCodes", [])).intersection(codes_to_move):
            continue
        # Google Play n'autorise qu'une seule release "completed" par piste
        if a.status == "completed" and r.get("status") == "completed":
            continue
        existing_rels.append(r)

    svc.edits().tracks().update(
        packageName=PKG,
        editId=eid,
        track=a.dst,
        body={"track": a.dst, "releases": [new_rel] + existing_rels},
    ).execute()
    finish(svc, eid, a.dry_run)

    pct = f" ({round(a.fraction * 100, 2):g} %)" if a.status == "inProgress" else " (100 %)"
    msg = (
        f"🚀 **Code de version `{', '.join(codes_to_move)}`** ({src.get('name') or 'sans nom'}) "
        f"envoyé de **`{a.src}`** vers **`{a.dst}`**{pct}\n"
        f"- Priorité de mise à jour dans l'application : **{a.priority}/5**\n"
        f"- Commentaires enregistrés : {a.notes.strip() if a.notes else '_(repris depuis internal)_'}"
    )
    log(msg)
    summary(msg)


def cmd_rollout(svc, a):
    eid = new_edit(svc)
    track = get_track(svc, eid, a.track)
    rel = next((r for r in track.get("releases", []) if r.get("status") == "inProgress"), None)
    if not rel:
        drop_edit(svc, eid)
        die(f"Aucun déploiement progressif en cours sur la piste « {a.track} ».")
    if a.fraction >= 1:
        rel["status"] = "completed"
        rel.pop("userFraction", None)
        after = "100 %"
    else:
        rel["userFraction"] = a.fraction
        after = f"{round(a.fraction * 100, 2):g} %"
    svc.edits().tracks().update(packageName=PKG, editId=eid, track=a.track, body=track).execute()
    finish(svc, eid, a.dry_run)
    msg = f"🚦 Déploiement sur **`{a.track}`** (code `{', '.join(rel['versionCodes'])}`) passé à **{after}**."
    log(msg)
    summary(msg)


def cmd_halt(svc, a):
    eid = new_edit(svc)
    track = get_track(svc, eid, a.track)
    rel = next((r for r in track.get("releases", []) if r.get("status") == "inProgress"), None)
    if not rel:
        drop_edit(svc, eid)
        die(f"Aucun déploiement progressif en cours à arrêter sur la piste « {a.track} ».")
    rel["status"] = "halted"
    svc.edits().tracks().update(packageName=PKG, editId=eid, track=a.track, body=track).execute()
    finish(svc, eid, a.dry_run)
    msg = f"⛔ Déploiement arrêté sur **`{a.track}`** (code `{', '.join(rel['versionCodes'])}`)."
    log(msg)
    summary(msg)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    sub.add_parser("max_code")

    m = sub.add_parser("promote")
    m.add_argument("--from", dest="src", default="internal")
    m.add_argument("--to", dest="dst", default="production")
    m.add_argument("--code", type=int, default=None)
    m.add_argument("--notes", default="")
    m.add_argument("--priority", type=int, default=5, choices=[0, 1, 2, 3, 4, 5])
    m.add_argument("--status", default="completed", choices=["completed", "inProgress"])
    m.add_argument("--fraction", type=float, default=1.0)
    m.add_argument("--dry-run", action="store_true")

    r = sub.add_parser("rollout")
    r.add_argument("--track", required=True)
    r.add_argument("--fraction", type=float, required=True)
    r.add_argument("--dry-run", action="store_true")

    h = sub.add_parser("halt")
    h.add_argument("--track", required=True)
    h.add_argument("--dry-run", action="store_true")

    a = p.parse_args()
    svc = service()
    fn = {
        "list": cmd_list,
        "max_code": cmd_max_code,
        "promote": cmd_promote,
        "rollout": cmd_rollout,
        "halt": cmd_halt,
    }[a.cmd]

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
