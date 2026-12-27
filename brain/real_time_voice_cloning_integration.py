"""Real-Time-Voice-Cloning integration for OKTIMAS.

Real-Time-Voice-Cloning (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CorentinJ/Real-Time-Voice-Cloning

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REAL_TIME_VOICE_CLONING_URL',)
_REAL_TIME_VOICE_CLONING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REAL_TIME_VOICE_CLONING_ENDPOINT = _val
        break
_REAL_TIME_VOICE_CLONING_AVAILABLE = bool(_REAL_TIME_VOICE_CLONING_ENDPOINT)
_REAL_TIME_VOICE_CLONING_IMPORT_ERROR = None if _REAL_TIME_VOICE_CLONING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Real-Time-Voice-Cloning adapter"
)


_logger = logging.getLogger("oktimas.real_time_voice_cloning")


def is_real_time_voice_cloning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REAL_TIME_VOICE_CLONING_AVAILABLE


def real_time_voice_cloning_memory_add(text: str, namespace: str = "real_time_voice_cloning") -> str:
    """Store a note in the OKTIMAS memory layer under the Real-Time-Voice-Cloning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def real_time_voice_cloning_memory_search(query: str, namespace: str = "real_time_voice_cloning", k: int = 3) -> list:
    """Search OKTIMAS memory for Real-Time-Voice-Cloning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def real_time_voice_cloning_get_info() -> dict:
    """Return Real-Time-Voice-Cloning integration info for discovery/registry."""
    return {
        "name": "Real-Time-Voice-Cloning",
        "repo": "https://github.com/CorentinJ/Real-Time-Voice-Cloning",
        "license": "unverified",
        "kind": "adapter",
        "available": _REAL_TIME_VOICE_CLONING_AVAILABLE,
        "load_error": _REAL_TIME_VOICE_CLONING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_real_time_voice_cloning_available",
            "real_time_voice_cloning_memory_add",
            "real_time_voice_cloning_memory_search",
        ],
    }


__all__ = [
    "is_real_time_voice_cloning_available",
    "real_time_voice_cloning_memory_add",
    "real_time_voice_cloning_memory_search",
    "real_time_voice_cloning_get_info",
]

if _REAL_TIME_VOICE_CLONING_AVAILABLE:
    _logger.info("Real-Time-Voice-Cloning adapter configured")
else:
    _logger.debug("Real-Time-Voice-Cloning adapter not configured")
