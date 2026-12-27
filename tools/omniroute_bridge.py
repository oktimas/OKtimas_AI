# File: tools/omniroute_bridge.py
"""OmniRoute bridge (Wave-5 repo #44, MIT, v3.8.53) — 352→1 gateway.

CLI lives on D: (npm-global trick). Usage patterns:
  omniroute proxy/model-status/etc — client calls via node entrypoint.
OKTIMAS uses it as the mega-gateway for chat models (150+ free tier).
"""
from __future__ import annotations

import subprocess

_BIN = r"D:\oktimas_workspace\npm-global\node_modules\omniroute\bin\omniroute.mjs"


def _run(args: list[str], timeout: int = 30) -> str:
    try:
        r = subprocess.run(["node", _BIN, *args], capture_output=True,
                           text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        return (r.stdout or r.stderr or "").strip()[:800]
    except Exception as e:  # noqa: BLE001
        return f"❌ {str(e)[:120]}"


def omniroute_status() -> str:
    return f"🌐 OmniRoute v3.8.53 — {_run(['--version'])}"


def omniroute_command(text: str = "") -> str:
    t = (text or "").strip()
    if t == "status":
        return omniroute_status()
    return "🌐 OMNIROUTE\n status — gateway check"


__all__ = ["omniroute_status", "omniroute_command"]
