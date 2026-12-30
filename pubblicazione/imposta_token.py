#!/usr/bin/env python3
"""Salva il token Instagram di @corpixel.body nei secret del repo GitHub, senza mostrarlo a schermo.

Chiede il token (non si vede mentre lo incolli), legge user_id e username da
Instagram, poi imposta i secret IG_ACCESS_TOKEN e IG_USER_ID con la CLI `gh`.
Il token non viene scritto in nessun file.

Accetta solo il token di @corpixel.body: quello di un altro profilo viene rifiutato.

Lo lancia windows/collega.ps1. Salva sul PC solo la DATA del token, per ricordare il rinnovo.
"""
import getpass
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

REPO = "carnedasosa/corpixel-instagram"
PROFILO = "corpixel.body"
API = "https://graph.instagram.com/v23.0"

token = getpass.getpass("Incolla il token e premi Invio (non si vede): ").strip()
if not token:
    sys.exit("Nessun token inserito.")

url = f"{API}/me?" + urllib.parse.urlencode({"fields": "user_id,username", "access_token": token})
try:
    with urllib.request.urlopen(url, timeout=30) as r:
        me = json.load(r)
except urllib.error.HTTPError as e:
    sys.exit(f"Instagram ha rifiutato il token ({e.code}). Rigeneralo e riprova.")

user_id, username = str(me["user_id"]), me.get("username", "?")
print(f"Token valido per @{username} (user_id {user_id}).")
if username.lower() != PROFILO:
    sys.exit(f"Atteso @{PROFILO}, trovato @{username}. Niente salvato.")
if input(f"Salvo i secret su GitHub ({REPO})? [s/N] ").strip().lower() != "s":
    sys.exit("Annullato, niente salvato.")

for name, value in (("IG_ACCESS_TOKEN", token), ("IG_USER_ID", user_id)):
    subprocess.run(["gh", "secret", "set", name, "-R", REPO], input=value, text=True, check=True)
Path(os.environ["LOCALAPPDATA"], "corpixel-token.txt").write_text(date.today().isoformat(), encoding="ascii")
print("Fatto: IG_ACCESS_TOKEN e IG_USER_ID salvati nei secret del repo.")
