"""Atomic file writes jo OneDrive/lock ke against bhi kaam karein.

Masla (2026-11-28): OneDrive-synced folder me `os.replace(tmp, target)` aksar
`PermissionError [WinError 5]` deta hai (OneDrive target ko lock karta hai).
Isse state save fail hota tha aur tests/agent jhoota error dete thay.

Hal: pehle atomic (tmp + replace). Agar OS mana kare, to seedha write (data safe,
atomicity kam) — aur `.tmp` saaf. Kuch bhi raise nahi hota; return me batate hain.
"""
from __future__ import annotations

import json
import os


def atomic_write_text(path: str, text: str, encoding: str = "utf-8") -> dict:
    """Text ko save karo; atomic try, phir direct fallback. Kabhi raise nahi."""
    tmp = path + ".tmp"
    try:
        d = os.path.dirname(os.path.abspath(path))
        if d:
            os.makedirs(d, exist_ok=True)
        with open(tmp, "w", encoding=encoding, newline="") as fh:
            fh.write(text)
        os.replace(tmp, path)
        return {"ok": True, "path": path, "mode": "atomic"}
    except OSError as exc:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass
        try:
            with open(path, "w", encoding=encoding, newline="") as fh:
                fh.write(text)
            return {"ok": True, "path": path, "mode": "direct",
                    "note": f"atomic replace blocked ({type(exc).__name__})"}
        except OSError as exc2:
            return {"ok": False, "path": path, "error": f"{type(exc2).__name__}: {exc2}"}


def atomic_write_json(path: str, obj, indent: int = 2) -> dict:
    """JSON save (atomic + fallback). Kabhi raise nahi."""
    try:
        text = json.dumps(obj, ensure_ascii=False, indent=indent, default=str)
    except (TypeError, ValueError) as exc:
        return {"ok": False, "path": path, "error": f"json encode failed: {exc}"}
    return atomic_write_text(path, text)
