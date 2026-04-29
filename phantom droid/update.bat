@echo off
title ⚡ SPY KILLER FORCE UPDATER v2.9.1 ⚡
color 0B
cd /d "%~dp0"
echo [🛰️] Membunuh Semua Mesin yang Tersangkut...
taskkill /F /IM adb.exe /T >nul 2>&1
taskkill /F /IM scrcpy.exe /T >nul 2>&1
timeout /t 2 >nul

echo [🗑️] Membuang Sisa-Sisa Mesin Lama...
del /F /Q scrcpy.exe adb.exe scrcpy-server SDL2.dll avcodec-60.dll avformat-60.dll avutil-58.dll swscale-7.dll AdbWinApi.dll AdbWinUsbApi.dll >nul 2>&1

echo [🛰️] CONNECTING TO ELITE COMMAND SERVER (v2.9.1 - SPY KILLER PRO)...
powershell -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://github.com/Genymobile/scrcpy/releases/download/v2.7/scrcpy-win64-v2.7.zip' -OutFile 'scrcpy-update.zip'"

echo [📦] EXTRACTING SKP CORE v2.9.1...
powershell -Command "Expand-Archive -Path 'scrcpy-update.zip' -DestinationPath 'temp_update' -Force"

echo [💾] INTEGRATING CORE TO SPY KILLER HEARTBEAT...
xcopy /Y /S "temp_update\scrcpy-win64-v2.7\*" "."

echo [🧹] Membersihkan Sisa Operasi...
del /F /Q scrcpy-update.zip
rmdir /Q /S temp_update

echo.
echo ✅ TOTAL SUCCESS! v2.9.1 SPY KILLER PRO ACTIVE.
echo Dashboard Anda Kini Adalah yang Tercanggih di Dunia.
echo Silakan Restart server.py Anda dan Klik #37.
pause
