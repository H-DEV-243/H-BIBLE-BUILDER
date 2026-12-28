#!/usr/bin/env python3
"""Invite toutes les versions plus anciennes que la production à se mettre à jour."""
import json
import os
import sys

from google.oauth2 import service_account
from googleapiclient.discovery import build

PACKAGE = os.environ["PACKAGE_NAME"]
DRY_RUN = os.environ.get("DRY_RUN", "true") == "true"

creds = service_account.Credentials.from_service_account_info(
    json.loads(os.environ["PLAY_STORE_JSON"]),
    scopes=["https://www.googleapis.com/auth/androidpublisher"],
)
service = build("androidpublisher", "v3", credentials=creds, cache_discovery=False)

# Dernier versionCode entièrement publié en production
edits = service.edits()
edit_id = edits.insert(packageName=PACKAGE, body={}).execute()["id"]
try:
    track = edits.tracks().get(
        packageName=PACKAGE, editId=edit_id, track="production"
    ).execute()
finally:
    edits.delete(packageName=PACKAGE, editId=edit_id).execute()

codes = [
    int(code)
    for release in track.get("releases", [])
    if release.get("status") == "completed"
    for code in release.get("versionCodes", [])
]
if not codes:
    sys.exit("Aucune version publiée à 100 % en production.")

latest = max(codes)
if latest <= 1:
    sys.exit("Aucune version plus ancienne à cibler.")

print(f"Dernière version : {latest}. Cible : versions 1 à {latest - 1}.")
if DRY_RUN:
    print("Simulation : rien n'a été envoyé.")
    sys.exit(0)

recovery = service.apprecovery()
draft = recovery.create(
    packageName=PACKAGE,
    body={
        "remoteInAppUpdate": {"isRemoteInAppUpdateRequested": True},
        "targeting": {
            "versionRange": {
                "versionCodeStart": "1",
                "versionCodeEnd": str(latest - 1),
            }
        },
    },
).execute()
recovery_id = draft["appRecoveryId"]
recovery.deploy(packageName=PACKAGE, appRecoveryId=recovery_id, body={}).execute()
print(f"Invitation déployée (action {recovery_id}).")
