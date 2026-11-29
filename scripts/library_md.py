#!/usr/bin/env python3
"""Génère ou met à jour PLAY_LIBRARY.md avec toutes les versions sur Google Play."""
import json
import os
import sys
from datetime import datetime, timezone

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

PKG = os.environ.get("PACKAGE_NAME", "com.h.h_bible")
OUT_FILE = os.environ.get("OUTPUT_MD", "PLAY_LIBRARY.md")
SCOPES = ["https://www.googleapis.com/auth/androidpublisher"]
SUMMARY = os.environ.get("GITHUB_STEP_SUMMARY")


def die(msg):
    print(f"::error::{msg}", file=sys.stderr)
    sys.exit(1)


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


def main():
    svc = service()
    edit = svc.edits().insert(packageName=PKG, body={}).execute()
    eid = edit["id"]

    track_by_code = {}
    name_by_code = {}
    status_by_code = {}
    library_codes = set()
    bundle_details = {}

    try:
        tracks_res = svc.edits().tracks().list(packageName=PKG, editId=eid).execute()
        for t in tracks_res.get("tracks", []):
            t_name = t.get("track", "?")
            for r in t.get("releases", []):
                r_name = r.get("name") or "—"
                r_status = r.get("status") or "?"
                for code in r.get("versionCodes", []):
                    c_int = int(code)
                    track_by_code.setdefault(c_int, []).append(t_name)
                    name_by_code[c_int] = r_name
                    status_by_code[c_int] = r_status

        for key, call in (("bundles", svc.edits().bundles()), ("apks", svc.edits().apks())):
            try:
                page_token = None
                while True:
                    kwargs = {"packageName": PKG, "editId": eid}
                    if page_token:
                        kwargs["pageToken"] = page_token
                    res = call.list(**kwargs).execute()
                    for item in res.get(key, []):
                        if "versionCode" in item:
                            c_int = int(item["versionCode"])
                            library_codes.add(c_int)
                            bundle_details[c_int] = item
                    page_token = res.get("nextPageToken")
                    if not page_token:
                        break
            except HttpError as e:
                print(f"::warning::Impossible de lister {key} : {e}", file=sys.stderr)
    finally:
        try:
            svc.edits().delete(packageName=PKG, editId=eid).execute()
        except HttpError:
            pass

    all_codes = sorted(set(track_by_code.keys()) | library_codes, reverse=True)
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines = [
        f"# 📚 Bibliothèque & Versions Google Play — `{PKG}`",
        "",
        f"> Dernière vérification : **{now_utc}** · Total : **{len(all_codes)}** version(s)",
        "",
        "| N° | Code de version (`versionCode`) | Nom de version | Piste(s) | État |",
        "|---|---|---|---|---|",
    ]

    if not all_codes:
        lines.append("| — | Aucune version trouvée | — | — | — |")
    else:
        for idx, code in enumerate(all_codes, start=1):
            pistes_list = sorted(set(track_by_code.get(code, [])))
            if "internal" in pistes_list:
                pistes_list.remove("internal")
                pistes_list.insert(0, "internal")
            pistes = ", ".join(pistes_list) if pistes_list else "Bibliothèque (hors piste)"

            nom = name_by_code.get(code)
            if not nom and code in bundle_details:
                nom = bundle_details[code].get("versionName") or "—"
            nom = nom or "—"
            etat = status_by_code.get(code, "dans la bibliothèque")
            lines.append(f"| #{idx} | **`{code}`** | {nom} | {pistes} | `{etat}` |")

    content = "\n".join(lines) + "\n"

    def strip_date(txt):
        return "\n".join(line for line in txt.splitlines() if not line.startswith("> Dernière vérification"))

    old_content = ""
    if os.path.exists(OUT_FILE):
        with open(OUT_FILE, "r", encoding="utf-8") as f:
            old_content = f.read()

    changed = strip_date(old_content) != strip_date(content)

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write(content)

    status_msg = (
        "🆕 **Nouvelle version détectée !** Le fichier `PLAY_LIBRARY.md` a été mis à jour."
        if changed
        else "ℹ️ Aucun ajout de version détecté par rapport à la liste enregistrée."
    )
    print(status_msg)
    summary(status_msg + "\n\n" + content)

    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            f.write(f"changed={'true' if changed else 'false'}\n")


if __name__ == "__main__":
    main()
