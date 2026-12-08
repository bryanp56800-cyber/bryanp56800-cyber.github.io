"""Télécharge sur TON ordinateur les extraits d'un pack (YouTube bloque les serveurs GitHub).

Prérequis (installés automatiquement par TELECHARGER_EXTRAITS.bat) : Python, FFmpeg, yt-dlp.

Utilisation : python telecharger_extraits.py chemin\\vers\\pack-....json
La vidéo source est téléchargée une fois, puis chaque extrait est découpé à la seconde près
avec FFmpeg, dans un dossier « extraits-... » à côté du .json, numéroté dans l'ordre.
"""
import glob
import json
import os
import subprocess
import sys


def secs(mmss: str) -> float:
    return sum(float(x) * m for x, m in zip(mmss.strip().split(":")[::-1], (1, 60, 3600)))


pack_path = sys.argv[1] if len(sys.argv) > 1 else input("Chemin du fichier .json : ").strip('" ')
with open(pack_path, encoding="utf-8") as f:
    data = json.load(f)
stem = os.path.splitext(os.path.basename(pack_path))[0].replace("pack-", "", 1)
out_dir = os.path.join(os.path.dirname(os.path.abspath(pack_path)), f"extraits-{stem[:40]}")
os.makedirs(out_dir, exist_ok=True)

# 1. la vidéo source entière, une seule fois (gardée pour relancer sans retélécharger)
source = glob.glob(os.path.join(out_dir, "_source.*"))
if not source:
    print("Téléchargement de la vidéo source (une seule fois)...")
    subprocess.run([sys.executable, "-m", "yt_dlp", "--no-playlist", "--no-warnings",
                    "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]/b",
                    "--merge-output-format", "mp4",
                    "-o", os.path.join(out_dir, "_source.%(ext)s"), data["url"]], check=True)
    source = glob.glob(os.path.join(out_dir, "_source.*"))
source = source[0]

# 2. chaque extrait découpé précisément (réencodage : durée exacte, début exact)
n = ok = total = 0
for i, line in enumerate(data["lignes"], 1):
    for j, c in enumerate(line["extraits"], 1):
        n += 1
        start, end = secs(c["debut"]), secs(c["fin"])
        dur = max(1.0, end - start)
        name = f"{n:02d}-phrase{i}-{j}.mp4"
        print(f"{name} : {c['debut']} → {c['fin']} ({dur:.0f} s)  {c['description']}")
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start:.2f}", "-i", source,
                            "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                            os.path.join(out_dir, name)])
        if r.returncode == 0:
            ok += 1
            total += dur
print(f"\n{ok}/{n} extraits ({total:.0f} s au total) dans {out_dir}")
