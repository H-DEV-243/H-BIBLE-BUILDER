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

raw_json = os.environ.get("PLAY_STORE_JSON", "").strip()
if not raw_json:
    sys.exit("Secret PLAY_STORE_JSON manquant ou vide.")

creds = service_account.Credentials.from_service_account_info(
    json.loads(raw_json),
    scopes=["https://www.googleapis.com/auth/androidpublisher"],
)
service = build("androidpublisher", "v3", credentials=creds, cache_discovery=False)

# 1. Récupérer le dernier versionCode en production (100 %)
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

print(f"Versions production (completed) : {codes}")
print(f"Dernière version : {latest}. Cible : versions 1 à {latest - 1}.")

recovery = service.apprecovery()

# 2. Lister (et éventuellement annuler) les actions en cours
if CANCEL_EXISTING:
    try:
        resp = recovery.list(packageName=PACKAGE, versionCode=latest).execute()
        actions = resp.get("recoveryActions", [])
        active = [
            a for a in actions
            if a.get("status") in {
                "RECOVERY_STATUS_ACTIVE",
                "RECOVERY_STATUS_DRAFT",
                "RECOVERY_STATUS_GENERATION_IN_PROGRESS",
            }
        ]
        if not active:
            print("Aucune action de récupération active à annuler.")
        for action in active:
            rec_id = action.get("id")
            status = action.get("status")
            if DRY_RUN:
                print(f"[Simulation] Annulerait l'action {rec_id} ({status}).")
            else:
                print(f"Annulation de l'action {rec_id} ({status})...")
                recovery.cancel(
                    packageName=PACKAGE, appRecoveryId=rec_id, body={}
                ).execute()
                print(f"Action {rec_id} annulée.")
    except HttpError as err:
        print(f"Avertissement lors de la vérification/annulation : {err}")

if DRY_RUN:
    print("Simulation : rien n'a été envoyé.")
    sys.exit(0)

# 3. Créer et déployer la nouvelle invitation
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
    recovery_id = draft["appRecoveryId"]
    recovery.deploy(packageName=PACKAGE, appRecoveryId=recovery_id, body={}).execute()
except HttpError as err:
    sys.exit(f"Erreur App Recovery API : {err}")

print(f"Invitation déployée (action {recovery_id}).")
