@echo off
title 🛡️ PHANTOM DROID v2.9.5 PRO - TACTICAL COMMAND CENTER 🛡️
color 0B
cd /d "%~dp0"

echo [🛰️] TERMINATING ZOMBIE PROCESSES...
taskkill /F /IM adb.exe /T >nul 2>&1
taskkill /F /IM scrcpy.exe /T >nul 2>&1
taskkill /F /IM cloudflared.exe /T >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5000') do taskkill /f /pid %%a >nul 2>&1
echo [✅] ENVIRONMENT PURGED.
echo.

echo [📡] SYNCING CORE DEPENDENCIES...
python -m pip install flask flask-cors requests --quiet
echo.

echo [🛰️] INITIATING TACTICAL DASHBOARD...
start "" "http://localhost:5000"
echo [📡] DEPLOYING PHANTOM SERVER v2.9.5 PRO...
echo.
:loop
python server.py
echo [!] SERVER MATI ATAU CRASH! Mengulang kembali dalam 5 detik...
timeout /t 5 /nobreak >nul
goto loop
