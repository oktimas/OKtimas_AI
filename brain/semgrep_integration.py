"""Semgrep integration for OKTIMAS.

Provides static-analysis scanning of OKTIMAS code and plugins via Semgrep.

License: LGPL-2.1 (used as a separate CLI tool via subprocess — compatible)
Original: https://github.com/semgrep/semgrep
"""

from __future__ import annotations

import logging
import shutil

# Semgrep - prefer python package, fall back to CLI
_SEMGREP_AVAILABLE = False
_SEMGREP_MODE = "none"

try:
    import semgrep  # noqa: F401
    _SEMGREP_AVAILABLE = True
    _SEMGREP_MODE = "python"
except Exception:
    try:
        if shutil.which("semgrep"):
            _SEMGREP_AVAILABLE = True
            _SEMGREP_MODE = "cli"
    except Exception:
        pass

_logger = logging.getLogger("oktimas.semgrep")


def is_semgrep_available() -> bool:
    """Check if Semgrep is usable (python package or CLI)."""
    return _SEMGREP_AVAILABLE


def semgrep_get_info() -> dict:
    """Return Semgrep integration info."""
    return {
        "name": "Semgrep",
        "url": "https://github.com/semgrep/semgrep",
        "license": "LGPL-2.1 (external CLI)",
        "available": _SEMGREP_AVAILABLE,
        "mode": _SEMGREP_MODE,
        "functions": [
            "is_semgrep_available",
            "semgrep_get_info",
            "semgrep_scan",
            "semgrep_memory_add",
            "semgrep_memory_search",
        ],
    }


def semgrep_scan(path: str = ".", config: str = "auto", timeout: int = 300) -> dict:
    """Run a Semgrep scan. Never raises; returns a summary dict."""
    if not _SEMGREP_AVAILABLE:
        return {"ok": False, "err": "semgrep not installed"}
    import subprocess
    try:
        proc = subprocess.run(
            ["semgrep", "--config", str(config), "--json", "--quiet", str(path)],
            capture_output=True, text=True, timeout=int(timeout), check=False,
        )
        return {
            "ok": proc.returncode == 0,
            "code": proc.returncode,
            "out": (proc.stdout or "")[:8000],
            "err": (proc.stderr or "")[:2000],
        }
    except Exception as e:
        _logger.error("semgrep scan failed: %s", e)
        return {"ok": False, "err": str(e)}


def semgrep_memory_add(text: str, namespace: str = "semgrep") -> str:
    """Store a security-scan note in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def semgrep_memory_search(query: str, namespace: str = "semgrep", k: int = 3) -> list:
    """Search security-scan notes via the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_semgrep_available",
    "semgrep_get_info",
    "semgrep_scan",
    "semgrep_memory_add",
    "semgrep_memory_search",
]

if _SEMGREP_AVAILABLE:
    _logger.info("Semgrep integration loaded (%s)", _SEMGREP_MODE)
else:
    _logger.debug("semgrep not installed - integration is no-op")