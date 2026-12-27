@echo off
title OKTIMAS - Mega setup (rclone)
echo.
echo  One-time Mega setup for rclone.
echo  In the menu that opens:
echo    1) n  = new remote
echo    2) name: mega
echo    3) storage type: mega
echo    4) user: your Mega email
echo    5) password: your Mega password (input is hidden)
echo    6) 2FA: enter the 6-digit code if your account has 2FA
echo    7) y  = confirm, then q to quit
echo.
echo  After this, run:  powershell -ExecutionPolicy Bypass -File D:\tools\backup_oktimas.ps1
echo.
pause
"D:\tools\rclone-v1.76.0-windows-amd64\rclone.exe" config
pause
