@echo off
chcp 65001 >nul
title Telechargement des extraits YouTube
cd /d "%~dp0"
echo.
echo === Telechargement des extraits du pack ===
echo.

set RELANCE=0
py -3 --version >nul 2>&1
if errorlevel 1 (
  echo Installation de Python, une seule fois...
  winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
  set RELANCE=1
)
where ffmpeg >nul 2>&1
if errorlevel 1 (
  echo Installation de FFmpeg, une seule fois...
  winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
  set RELANCE=1
)
where deno >nul 2>&1
if errorlevel 1 (
  echo Installation de Deno, utilise par yt-dlp pour YouTube, une seule fois...
  winget install -e --id DenoLand.Deno --accept-source-agreements --accept-package-agreements
  set RELANCE=1
)
if "%RELANCE%"=="1" (
  echo.
  echo Installation terminee. Ferme cette fenetre puis double-clique a nouveau sur ce fichier.
  pause
  exit /b
)

echo Mise a jour de yt-dlp...
py -3 -m pip install -q -U yt-dlp
echo.

rem Script Python : a cote du .bat (zip) ou telecharge depuis le site
set SCRIPT=%~dp0telecharger_extraits.py
if not exist "%SCRIPT%" (
  set SCRIPT=%TEMP%\telecharger_extraits.py
  curl -s -L -o "%TEMP%\telecharger_extraits.py" https://bryanp56800-cyber.github.io/telecharger_extraits.py
)

rem Pack : un .json a cote du .bat, sinon le plus recent "pack-*.json" de Telechargements
set PACK=
for %%f in ("%~dp0pack-*.json") do set PACK=%%f
if not defined PACK (
  for /f "delims=" %%f in ('dir /b /o:d "%USERPROFILE%\Downloads\pack-*.json" 2^>nul') do set PACK=%USERPROFILE%\Downloads\%%f
)
if not defined PACK (
  echo Aucun pack trouve. Enregistre d'abord la piece jointe "pack-....json" de l'e-mail
  echo dans ton dossier Telechargements, puis relance ce fichier.
  pause
  exit /b
)
echo Pack : %PACK%
echo.
py -3 "%SCRIPT%" "%PACK%"
echo.
echo Termine : les extraits sont dans un dossier "extraits-..." a cote du pack.
explorer "%USERPROFILE%\Downloads"
pause
