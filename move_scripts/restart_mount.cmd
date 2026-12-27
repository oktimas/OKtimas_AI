@echo off
taskkill /IM rclone.exe /F >nul 2>&1
taskkill /IM terabox-drive.exe /F >nul 2>&1
taskkill /IM tbx-core.exe /F >nul 2>&1
timeout /t 4 /nobreak >nul
start "" "C:\Program Files\TeraBox Drive\terabox-drive.exe"
exit /b 0