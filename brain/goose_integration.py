"""Goose integration for OKTIMAS.

Provides access to Block's Goose — an open-source, extensible on-machine AI
agent that runs commands, edits code and automates developer tasks.

License: Apache 2.0 (compatible with OKTIMAS)
Original: https://github.com/block/goose
"""

from __future__ import annotations

import logging
import shutil

# Goose - check for the binary on PATH
_GOOSE_AVAILABLE = False

try:
    _GOOSE_AVAILABLE = shutil.which("goose") is not None
except Exception:
    _GOOSE_AVAILABLE = False

_logger = logging.getLogger("oktimas.goose")


def is_goose_available() -> bool:
    """Check if the `goose` CLI is on PATH."""
    return _GOOSE_AVAILABLE


def goose_get_info() -> dict:
    """Return Goose integration info."""
    return {
        "name": "Goose",
        "url": "https://github.com/block/goose",
        "license": "Apache-2.0",
        "available": _GOOSE_AVAILABLE,
        "functions": [
            "is_goose_available",
            "goose_get_info",
            "goose_run",
            "goose_memory_add",
            "goose_memory_search",
        ],
    }


def goose_run(instruction: str, timeout: int = 180) -> dict:
    """Run Goose with an instruction (non-interactive). Never raises."""
    if not _GOOSE_AVAILABLE:
        return {"ok": False, "err": "goose CLI not installed"}
    import subprocess
    try:
        proc = subprocess.run(
            ["goose", "run", "-t", str(instruction)],
            capture_output=True, text=True, timeout=int(timeout), check=False,
        )
        return {
            "ok": proc.returncode == 0,
            "code": proc.returncode,
            "out": (proc.stdout or "")[:8000],
            "err": (proc.stderr or "")[:2000],
        }
    except Exception as e:
        _logger.error("goose run failed: %s", e)
        return {"ok": False, "err": str(e)}


def goose_memory_add(text: str, namespace: str = "goose") -> str:
    """Store a Goose note in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def goose_memory_search(query: str, namespace: str = "goose", k: int = 3) -> list:
    """Search Goose notes via the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_goose_available",
    "goose_get_info",
    "goose_run",
    "goose_memory_add",
    "goose_memory_search",
]

if _GOOSE_AVAILABLE:
    _logger.info("Goose integration loaded successfully")
else:
    _logger.debug("goose CLI not found on PATH - integration is no-op")