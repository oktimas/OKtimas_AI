# -*- coding: utf-8 -*-
"""OKTIMAS Desktop launcher v6 — ek hi badan (web dashboard ka native app window).

Startup shortcut isi file ko target karta hai:
  pythonw.exe "C:\\Users\\Ibm\\OneDrive\\Desktop\\OKtimas_AI\\OKTIMAS_Desktop.pyw"

Ye launcher khud koi UI nahi banata — wahi web dashboard (localhost:8766)
Chrome/Edge --app window me maximized kholta hai. Single instance guarded.
Sirf agar koi browser na mile to purana native tkinter UI fallback chalta hai.
"""
import os
import sys
import traceback

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
if BASE not in sys.path:
    sys.path.insert(0, BASE)

os.makedirs(os.path.join(BASE, "logs"), exist_ok=True)
_log = open(os.path.join(BASE, "logs", "desktop.log"), "a", encoding="utf-8", buffering=1)
sys.stdout = _log
sys.stderr = _log

_result = "unknown"
try:
    from brain.desktop_shell import launch
    _result = launch()
    print("OKTIMAS Desktop shell:", _result)
except Exception:
    _result = "error"
    traceback.print_exc()

if _result in ("no-browser", "error") or str(_result).startswith("error"):
    try:
        from brain.desktop_app import launch as legacy_launch
        print("Fallback: legacy native UI")
        legacy_launch()
    except Exception:
        traceback.print_exc()
