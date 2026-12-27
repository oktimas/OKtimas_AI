@echo off
rem Mount one CloudStoreX Google Drive remote with rclone + WinFsp.
rem Usage: mount_cloud.cmd <remote> <target>
rem    <target> may be a drive letter (T:) or a directory (C:\oktmount\t).
rem The directory form is what works when a stale WinFsp mount point blocks the
rem letter (STATUS_OBJECT_NAME_COLLISION) and WinFsp.Launcher cannot be restarted
rem without admin rights.
setlocal
set "RC=C:\Users\Ibm\AppData\Local\Programs\CloudStoreX\tools\rclone\rclone.exe"
set "CFG=%LOCALAPPDATA%\CloudStoreX\rclone.conf"
set "PC=C:\Users\Ibm\AppData\Local\Programs\CloudStoreX\cpx.exe secret emit-config-pass"
set "TGT=%~2"
set "LOG=%LOCALAPPDATA%\CloudStoreX\logs\mount-%TGT::=_%.log"
rem Cache goes to D: because C: is full (keep C: for the protected apps).
set "CACHE=D:\_rclone_cache\%TGT::=_%"
if not exist "%CACHE%" mkdir "%CACHE%" >nul 2>&1
if not exist "%~2" mkdir "%~2" >nul 2>&1
"%RC%" --config "%CFG%" mount %~1: "%~2" ^
  --password-command "%PC%" ^
  --cache-dir "%CACHE%" ^
  --vfs-cache-mode writes ^
  --vfs-cache-max-size 64M ^
  --vfs-cache-min-free-space 350M ^
  --vfs-cache-max-age 1h ^
  --dir-cache-time 30m ^
  --poll-interval 30s ^
  --buffer-size 16M ^
  --log-level ERROR ^
  --log-file "%LOG%"
endlocal
