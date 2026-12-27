"""Gitleaks integration for OKTIMAS.

Provides secret scanning for repos and working trees via Gitleaks, so OKTIMAS
never commits API keys or tokens.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/gitleaks/gitleaks
"""

from __future__ import annotations

import logging
import shutil

# Gitleaks - check for the binary on PATH
_GITLEAKS_AVAILABLE = False
try:
    _GITLEAKS_AVAILABLE = shutil.which("gitleaks") is not None
except Exception:
    _GITLEAKS_AVAILABLE = False

_logger = logging.getLogger("oktimas.gitleaks")


def is_gitleaks_available() -> bool:
    """Check if the `gitleaks` binary is on PATH."""
    return _GITLEAKS_AVAILABLE


def gitleaks_get_info() -> dict:
    """Return Gitleaks integration info."""
    return {
        "name": "Gitleaks",
        "url": "https://github.com/gitleaks/gitleaks",
        "license": "MIT",
        "available": _GITLEAKS_AVAILABLE,
        "functions": [
            "is_gitleaks_available",
            "gitleaks_get_info",
            "gitleaks_scan",
            "gitleaks_memory_add",
            "gitleaks_memory_search",
        ],
    }


def gitleaks_scan(path: str = ".", timeout: int = 300) -> dict:
    """Scan a directory for leaked secrets. Findings are reported, never printed raw."""
    if not _GITLEAKS_AVAILABLE:
        return {"ok": False, "err": "gitleaks not installed"}
    import subprocess
    try:
        proc = subprocess.run(
            ["gitleaks", "detect", "--no-git", "--source", str(path), "--report-format", "json"],
            capture_output=True, text=True, timeout=int(timeout), check=False,
        )
        # exit code 1 = leaks found; surface only a count, not the secrets themselves
        return {
            "ok": proc.returncode == 0,
            "code": proc.returncode,
            "leaks_found": proc.returncode != 0,
            "report_chars": len(proc.stdout or ""),
            "err": (proc.stderr or "")[:1000],
        }
    except Exception as e:
        _logger.error("gitleaks scan failed: %s", e)
        return {"ok": False, "err": str(e)}


def gitleaks_memory_add(text: str, namespace: str = "gitleaks") -> str:
    """Store a secret-scan note (never the secret itself)."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gitleaks_memory_search(query: str, namespace: str = "gitleaks", k: int = 3) -> list:
    """Search secret-scan notes via the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_gitleaks_available",
    "gitleaks_get_info",
    "gitleaks_scan",
    "gitleaks_memory_add",
    "gitleaks_memory_search",
]

if _GITLEAKS_AVAILABLE:
    _logger.info("Gitleaks integration loaded successfully")
else:
    _logger.debug("gitleaks binary not found - integration is no-op")