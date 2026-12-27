@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
set PY=C:\Python315\python.exe
set LOG=docs\repo_queue_parts
if not exist "%LOG%" mkdir "%LOG%"

echo ============================================================
echo  OKTIMAS CAD/CNC 690-list — long clone + cloud bundle run
echo  Start: %DATE% %TIME%
echo  Storage: C:/D: ko chhoda nahi jata; F: (USB) scratch, cloud bundles
echo ============================================================
echo.

for /L %%i in (1,1,30) do (
  echo --- round %%i  (%DATE% %TIME%) ---
  "%PY%" -X utf8 -u scripts\cad690_clone.py --workers 2 --timeout 600 --retry-failed --max-hours 3 >> "%LOG%\cad690_clone_manual.log" 2>&1
  "%PY%" -X utf8 -u scripts\cad690_bundle_pass.py --workers 3 --timeout 240 --max-bundle-mb 25 --max-hours 3 --retry-failed >> "%LOG%\cad690_bundles_manual.log" 2>&1
  "%PY%" -X utf8 scripts\cad690_audit.py >> "%LOG%\cad690_audit_manual.log" 2>&1
  timeout /t 60 /nobreak >nul
)

echo.
echo ============================================================
echo  Run khatam. Ab ye chala kar report refresh karein:
echo    "%PY%" scripts\build_wave_cad690.py
echo    "%PY%" scripts\cad690_register.py
echo    "%PY%" scripts\cad690_report.py
echo  Logs folder: %LOG%
echo ============================================================
pause
