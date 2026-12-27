"""FinRobot V0 bridge for OKTIMAS — via Python 3.10 venv (Wave 19 final).

FinRobot (AI4Finance, Apache-2.0) V0 autogen package runs only in the
venv310 interpreter (pydantic/autogen pins). OKTIMAS calls it through the
same subprocess bridge pattern as CrewAI/NeMo.

SAFETY (hard rule): paper-trading ONLY. No live broker, no real order
execution path is exposed by this bridge. Keys inherited from env.
"""
from __future__ import annotations

import os
import subprocess

_VENV_PY = r"D:\oktimas_workspace\venv310\Scripts\python.exe"


def is_finrobot_available() -> bool:
    """True when the venv310 interpreter + finrobot package exist."""
    if not os.path.exists(_VENV_PY):
        return False
    try:
        out = subprocess.run(
            [_VENV_PY, "-c", "import finrobot; print('1')"],
            capture_output=True, text=True, timeout=30,
        )
        return out.returncode == 0
    except Exception:  # noqa: BLE001
        return False


def run_finrobot_script(code: str, timeout: int = 180) -> str:
    """Execute FinRobot analysis code inside venv310 (paper-only bridge)."""
    if not os.path.exists(_VENV_PY):
        return "❌ venv310 missing"
    try:
        r = subprocess.run(
            [_VENV_PY, "-c", code], capture_output=True, text=True,
            timeout=timeout, encoding="utf-8", errors="replace",
        )
        out = (r.stdout or "").strip()
        err = (r.stderr or "").strip()
        if r.returncode == 0:
            return out or "(no output)"
        return f"❌ venv exit {r.returncode}: {err[-800:]}"
    except subprocess.TimeoutExpired:
        return f"❌ FinRobot run timeout ({timeout}s)"


def finrobot_market_analysis_note(ticker: str) -> str:
    """Demo entry: prepare a paper-only market analysis snippet for a ticker."""
    code = (
        "import finrobot  # noqa\n"
        "print('finrobot module ready; paper-only mode')\n"
        f"print('ticker requested: {ticker}')\n"
        "print('NOTE: analysis agent needs OPENAI/ANALYTICS keys; "
        "no live orders ever')\n"
    )
    return run_finrobot_script(code)


__all__ = ["is_finrobot_available", "run_finrobot_script",
           "finrobot_market_analysis_note"]
