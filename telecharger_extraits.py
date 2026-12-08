"""Télécharge sur TON ordinateur les extraits d'un pack (YouTube bloque les serveurs GitHub).

Prérequis (une seule fois, Windows) :
    winget install Python.Python.3.12
    winget install Gyan.FFmpeg
    pip install yt-dlp

Utilisation : télécharge le zip « videos » du run, puis
    python telecharger_extraits.py chemin\\vers\\le-pack.json
Les extraits arrivent dans un dossier « extraits » à côté du .json, numérotés dans l'ordre.
"""
import json
import os
import subprocess
import sys

pack_path = sys.argv[1] if len(sys.argv) > 1 else input("Chemin du fichier .json : ").strip('" ')
with open(pack_path, encoding="utf-8") as f:
    data = json.load(f)
stem = os.path.splitext(os.path.basename(pack_path))[0].replace("pack-", "", 1)
out_dir = os.path.join(os.path.dirname(os.path.abspath(pack_path)), f"extraits-{stem[:40]}")
os.makedirs(out_dir, exist_ok=True)

n = ok = 0
for i, line in enumerate(data["lignes"], 1):
    for j, c in enumerate(line["extraits"], 1):
        n += 1
        name = f"{n:02d}-phrase{i}-{j}"
        print(f"{name} : {c['debut']} → {c['fin']}  {c['description']}")
        r = subprocess.run([
            sys.executable, "-m", "yt_dlp", "-q", "--no-warnings", "--no-playlist",
            "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]/b",
            "--merge-output-format", "mp4",
            "--download-sections", f"*{c['debut']}-{c['fin']}", "--force-keyframes-at-cuts",
            "-o", os.path.join(out_dir, f"{name}.%(ext)s"), data["url"]])
        ok += r.returncode == 0
print(f"\n{ok}/{n} extraits dans {out_dir}")
