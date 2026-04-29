@echo off
title 🌐 SPY KILLER SHADOW MESH INSTALLER 🌐
color 0B
cd /d "%~dp0"

echo [🛰️] Menjemput Mesin SHADOW_MESH (Cloudflare v2)...
set "SH_URL=https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"

powershell -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; try { Invoke-WebRequest -Uri '%SH_URL%' -OutFile 'cloudflared.exe' -ErrorAction Stop; echo '✅ Shadow Mesh Berhasil Terpasang!'; } catch { echo '❌ DOWNLOAD GAGAL! Periksa koneksi internet.'; exit 1 }"

if exist cloudflared.exe (
   echo.
   echo ✅ KONFIGURASI SUKSES!
   echo Mesin sudah disamarkan sebagai 'cloudflared.exe'.
) else (
   echo [❌] GAGAL: File tidak muncul.
)

pause
