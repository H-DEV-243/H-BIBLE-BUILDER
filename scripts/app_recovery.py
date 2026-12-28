#!/usr/bin/env python3
"""Invite toutes les versions plus anciennes que la production à se mettre à jour."""
import json
import os
import sys

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

PACKAGE = os.environ["PACKAGE_NAME"]
DRY_RUN = os.environ.get("DRY_RUN", "true").strip().lower() in {"1", "true", "yes"}
CANCEL_EXISTING = os.environ.get("CANCEL_EXISTING", "false").strip().lower() in {
    "1",
    "true",
    "yes",
}
RECOVERY_ID_INPUT = os.environ.get("RECOVERY_ID", "").strip()


def log(msg: str) -> None:
    print(msg, flush=True)


raw_json = os.environ.get("PLAY_STORE_JSON", "").strip()
if not raw_json:
    sys.exit("Secret PLAY_STORE_JSON manquant ou vide.")

creds = service_account.Credentials.from_service_account_info(
    json.loads(raw_json),
    scopes=["https://www.googleapis.com/auth/androidpublisher"],
)
service = build("androidpublisher", "v3", credentials=creds, cache_discovery=False)
recovery = service.apprecovery()

# 1. Annulation directe si un ID est fourni (évite le quota de list)
if CANCEL_EXISTING and RECOVERY_ID_INPUT:
    if DRY_RUN:
        log(f"[Simulation] Annulerait l'action {RECOVERY_ID_INPUT}.")
    else:
        try:
            recovery.cancel(
                packageName=PACKAGE, appRecoveryId=RECOVERY_ID_INPUT, body={}
            ).execute()
            log(f"Action {RECOVERY_ID_INPUT} annulée.")
        except HttpError as err:
            sys.exit(f"Échec annulation {RECOVERY_ID_INPUT} : {err}")

# 2. Dernier versionCode publié à 100 % en production
edits = service.edits()
edit_id = None
try:
    edit_id = edits.insert(packageName=PACKAGE, body={}).execute()["id"]
    track = edits.tracks().get(
        packageName=PACKAGE, editId=edit_id, track="production"
    ).execute()
except HttpError as err:
    sys.exit(f"Erreur lecture piste production ({PACKAGE}) : {err}")
finally:
    if edit_id:
        try:
            edits.delete(packageName=PACKAGE, editId=edit_id).execute()
        except HttpError:
            pass

codes = sorted({
    int(code)
    for release in track.get("releases", [])
    if release.get("status") == "completed"
    for code in release.get("versionCodes", [])
})
if not codes:
    sys.exit("Aucune version publiée à 100 % en production.")

latest = max(codes)
if latest <= 1:
    sys.exit("Aucune version plus ancienne à cibler.")

log(f"Versions production (completed) : {codes}")
log(f"Dernière version : {latest}. Cible : versions 1 à {latest - 1}.")

# 3. Un seul appel list max si demandé sans ID (pour ménager le quota)
if CANCEL_EXISTING and not RECOVERY_ID_INPUT:
    try:
        resp = recovery.list(packageName=PACKAGE, versionCode=latest).execute()
        actions = resp.get("recoveryActions", [])
        if not actions:
            log("Aucune action retournée par appRecoveries.list.")
        for action in actions:
            rec_id = (
                action.get("appRecoveryId")
                or action.get("id")
                or action.get("name", "").split("/")[-1]
            )
            status = str(action.get("status", "")).upper()
            log(f"Action trouvée : id={rec_id}, status={status}")
            if not rec_id or any(k in status for k in ("CANCEL", "COMPLETE", "DONE")):
                continue
            if DRY_RUN:
                log(f"[Simulation] Annulerait l'action {rec_id}.")
            else:
                recovery.cancel(
                    packageName=PACKAGE, appRecoveryId=str(rec_id), body={}
                ).execute()
                log(f"Action {rec_id} annulée.")
    except HttpError as err:
        log(f"List ignoré (quota/API) : {err}")

if DRY_RUN:
    log("Simulation : rien n'a été envoyé.")
    sys.exit(0)

# 4. Créer et déployer la nouvelle invitation
body = {
    "remoteInAppUpdate": {"isRemoteInAppUpdateRequested": True},
    "targeting": {
        "allUsers": {"isAllUsersRequested": True},
        "versionRange": {
            "versionCodeStart": "1",
            "versionCodeEnd": str(latest - 1),
        },
    },
}

try:
    draft = recovery.create(packageName=PACKAGE, body=body).execute()
    recovery_id = draft.get("appRecoveryId") or draft.get("id")
    recovery.deploy(packageName=PACKAGE, appRecoveryId=recovery_id, body={}).execute()
except HttpError as err:
    sys.exit(f"Erreur App Recovery API : {err}")

log(f"Invitation déployée (action {recovery_id}).")
