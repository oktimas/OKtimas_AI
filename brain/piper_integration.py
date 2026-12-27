"""Piper integration for OKTIMAS.

Piper (GPL-3.0-or-later) [705] — optional Python package bridge with OKTIMAS memory.
https://github.com/rhasspy/piper

License: GPL-3.0-or-later. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PIPER_AVAILABLE = False
_PIPER_IMPORT_ERROR = None
try:
    import piper  # type: ignore
    _PIPER_AVAILABLE = True
    _PIPER_IMPORT_ERROR = None
except BaseException as exc:
    _PIPER_AVAILABLE = False
    _PIPER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.piper")
_ENV_REQUIRED = ()


def is_piper_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PIPER_AVAILABLE


def piper_memory_add(text: str, namespace: str = "piper") -> str:
    """Store a note in the OKTIMAS memory layer under the Piper namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def piper_memory_search(query: str, namespace: str = "piper", k: int = 3) -> list:
    """Search OKTIMAS memory for Piper notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def piper_get_info() -> dict:
    """Return Piper integration info for discovery/registry."""
    info = {
        "name": "Piper",
        "repo": "https://github.com/rhasspy/piper",
        "license": "GPL-3.0-or-later",
        "package": "piper-tts",
        "available": _PIPER_AVAILABLE,
        "load_error": _PIPER_IMPORT_ERROR,
        "capabilities": [
            "is_piper_available",
            "piper_memory_add",
            "piper_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_piper_available",
    "piper_memory_add",
    "piper_memory_search",
    "piper_get_info",
]

if _PIPER_AVAILABLE:
    _logger.info("Piper integration loaded")
else:
    _logger.debug("Piper not available - no-op bridge")
