@echo off
echo ==============================================
echo SPY KILLER PRO - FIREWALL OPENER (ADMIN MODE)
echo ==============================================
echo Sedang mendaftarkan izin Port 5000 ke Windows Firewall...

netsh advfirewall firewall add rule name="Spy Killer Server" dir=in action=allow protocol=TCP localport=5000

echo.
echo ✅ SELESAI! Gerbang Port 5000 sekarang sudah TERBUKA.
echo Dashboard Anda sekarang sudah bisa diakses dari HP/PC lain di Subnet berbeda.
echo.
pause
