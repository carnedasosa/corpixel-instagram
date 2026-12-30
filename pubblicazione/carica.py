#!/usr/bin/env python3
"""Mette un reel in calendario: copia video e copertina, prende la didascalia inglese da DIDASCALIE.md.

Uso (dalla cartella corpixel-instagram):
  python -X utf8 pubblicazione/carica.py 02-pizza 2026-12-31T18:00     # ora italiana
  python -X utf8 pubblicazione/carica.py --togli 02-pizza              # lo toglie dal calendario
Poi: git add -A, commit e push. Dal push il reel esce da solo alla sua ora.
"""
import argparse
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

from PIL import Image

QUI = Path(__file__).resolve().parent
PROGETTO = QUI.parents[1]                 # la cartella CORPIXEL
REEL = PROGETTO / "reel-inglese"
CALENDARIO, STATO = QUI / "calendario.json", QUI / "pubblicati.json"


def didascalia(rid):
    testo = (PROGETTO / "DIDASCALIE.md").read_text(encoding="utf-8")
    m = re.search(rf"Video: `reel-inglese/{re.escape(rid)}\.mp4`.*?```\n(.*?)\n```", testo, re.S)
    if not m:
        sys.exit(f"In DIDASCALIE.md non trovo la didascalia di {rid}")
    cap = m.group(1).strip()
    if len(cap) > 2200:
        sys.exit(f"Didascalia di {len(cap)} caratteri: il massimo è 2200")
    return cap


def main():
    p = argparse.ArgumentParser()
    p.add_argument("id")
    p.add_argument("quando", nargs="?")
    p.add_argument("--togli", action="store_true")
    a = p.parse_args()
    cal = json.loads(CALENDARIO.read_text(encoding="utf-8")) if CALENDARIO.exists() else {"fuso_orario": "Europe/Rome", "post": []}
    fatti = json.loads(STATO.read_text(encoding="utf-8")) if STATO.exists() else {}
    if a.id in fatti:
        sys.exit(f"{a.id} è già uscito il {fatti[a.id]['pubblicato']}")
    altri = [x for x in cal["post"] if x["id"] != a.id]
    if not a.togli:
        if not a.quando:
            sys.exit("Manca la data, per esempio 2026-12-31T18:00")
        quando = datetime.strptime(a.quando, "%Y-%m-%dT%H:%M")
        cap = didascalia(a.id)
        video, cover = REEL / f"{a.id}.mp4", REEL / f"{a.id}-copertina.png"
        for f in (video, cover):
            if not f.exists():
                sys.exit(f"Manca {f}")
        if video.stat().st_size > 95e6:
            sys.exit("Video oltre 95 MB: GitHub non lo accetta")
        (QUI / "video").mkdir(exist_ok=True)
        (QUI / "jpg").mkdir(exist_ok=True)
        shutil.copyfile(video, QUI / "video" / video.name)
        Image.open(cover).convert("RGB").save(QUI / "jpg" / f"{a.id}-copertina.jpg", "JPEG", quality=95, subsampling=0)
        altri.append({"id": a.id, "quando": quando.strftime("%Y-%m-%dT%H:%M"), "video": video.name,
                      "copertina": f"{a.id}-copertina.jpg", "caption": cap, "etichetta_ia": False, "primo_commento": ""})
    cal["post"] = sorted(altri, key=lambda x: x["quando"])
    CALENDARIO.write_text(json.dumps(cal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    for x in cal["post"]:
        print(x["quando"], x["id"], "(uscito)" if x["id"] in fatti else "", "·", x["caption"].splitlines()[0])


if __name__ == "__main__":
    main()
