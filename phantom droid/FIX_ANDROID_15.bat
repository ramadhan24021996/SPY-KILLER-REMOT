@echo off
title 🛡️ SPY KILLER ANDROID 15 "NUKLIR" FIX 🛡️
color 0C
cd /d "%~dp0"

echo [🛰️] 1. Membunuh paksa mesin yang sedang jalan...
taskkill /F /IM adb.exe /T >nul 2>&1
taskkill /F /IM scrcpy.exe /T >nul 2>&1
timeout /t 2 >nul

echo [🗑️] 2. Membuang jantung lama yang rusak (v2.1)...
del /F /Q scrcpy.exe adb.exe scrcpy-server SDL2.dll avcodec-60.dll avformat-60.dll >nul 2>&1

echo [🛰️] 3. Menjemput Mesin Android 15 (v2.7) dari Markas GenyMobile...
powershell -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://github.com/Genymobile/scrcpy/releases/download/v2.7/scrcpy-win64-v2.7.zip' -OutFile 'v27.zip'"

echo [📦] 4. Memasang Jantung Baru (v2.7)...
powershell -Command "Expand-Archive -Path 'v27.zip' -DestinationPath 'v27temp' -Force"
xcopy /Y /S "v27temp\scrcpy-win64-v2.7\*" "."

echo [🧹] 5. Membersihkan Sisa Operasi...
del /F /Q v27.zip
rmdir /Q /S v27temp

echo.
echo ✅ FIX SELESAI! HP Android 15 Anda Kini Sudah Berhasil Ditaklukkan.
echo Silakan Jalankan bat.bat kembali dan Lihat Hasilnya.
pause
