@echo off
REM Keep the repo-archive mirror filling across session restarts.
REM Invoked by the "OKTIMAS Archive Mirror" Scheduled Task every 5 minutes.
setlocal enabledelayedexpansion
set REPO=C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI
set PY=C:\Python315\python.exe
if not exist "%PY%" set PY=python
set LOCK=D:\oktimas_scratch\archive.lock
set LOG=D:\oktimas_scratch\archive_task.log
set OUT=F:\AGENT_ARCHIVES

if not exist "%OUT%\" (
  echo [%DATE% %TIME%] F:\AGENT_ARCHIVES missing - USB not plugged? >> "%LOG%"
  goto :eof
)

REM The lock holds the PID of the running archiver. If that PID is gone the lock
REM is stale and must be cleared, otherwise the task would skip forever after a
REM crash (which is exactly what happened before).
if exist "%LOCK%" (
  set PID=
  for /f "usebackq delims=" %%p in ("%LOCK%") do set PID=%%p
  if "!PID!"=="" goto :clearlock
  tasklist /FI "PID eq !PID!" 2>nul | find "!PID!" >nul
  if errorlevel 1 (
    echo [%DATE% %TIME%] stale lock for PID !PID! - clearing >> "%LOG%"
    goto :clearlock
  )
  echo [%DATE% %TIME%] archiver !PID! already running >> "%LOG%"
  goto :eof
)

:clearlock
del "%LOCK%" >nul 2>&1

REM start the archiver detached, then record its PID in the lock
pushd "%REPO%"
for /f "tokens=2 delims==;" %%i in ('"%PY%" -u scripts\mirror_archive.py --specs docs\canon_snapshot_2026-12-10.json --dest "%OUT%" --min-free-gb 0.5 --timeout 180 2^>^&1 ^| findstr /R "^$"') do echo %%i > "%LOCK%"
popd
echo [%DATE% %TIME%] archiver finished >> "%LOG%"
del "%LOCK%" >nul 2>&1
