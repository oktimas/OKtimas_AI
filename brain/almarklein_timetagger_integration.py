"""almarklein/timetagger integration for OKTIMAS.

almarklein/timetagger (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/almarklein/timetagger

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALMARKLEIN_TIMETAGGER_URL',)
_ALMARKLEIN_TIMETAGGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALMARKLEIN_TIMETAGGER_ENDPOINT = _val
        break
_ALMARKLEIN_TIMETAGGER_AVAILABLE = bool(_ALMARKLEIN_TIMETAGGER_ENDPOINT)
_ALMARKLEIN_TIMETAGGER_IMPORT_ERROR = None if _ALMARKLEIN_TIMETAGGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the almarklein/timetagger adapter"
)


_logger = logging.getLogger("oktimas.almarklein_timetagger")


def is_almarklein_timetagger_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALMARKLEIN_TIMETAGGER_AVAILABLE


def almarklein_timetagger_memory_add(text: str, namespace: str = "almarklein_timetagger") -> str:
    """Store a note in the OKTIMAS memory layer under the almarklein/timetagger namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def almarklein_timetagger_memory_search(query: str, namespace: str = "almarklein_timetagger", k: int = 3) -> list:
    """Search OKTIMAS memory for almarklein/timetagger notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def almarklein_timetagger_get_info() -> dict:
    """Return almarklein/timetagger integration info for discovery/registry."""
    return {
        "name": "almarklein/timetagger",
        "repo": "https://github.com/almarklein/timetagger",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALMARKLEIN_TIMETAGGER_AVAILABLE,
        "load_error": _ALMARKLEIN_TIMETAGGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_almarklein_timetagger_available",
            "almarklein_timetagger_memory_add",
            "almarklein_timetagger_memory_search",
        ],
    }


__all__ = [
    "is_almarklein_timetagger_available",
    "almarklein_timetagger_memory_add",
    "almarklein_timetagger_memory_search",
    "almarklein_timetagger_get_info",
]

if _ALMARKLEIN_TIMETAGGER_AVAILABLE:
    _logger.info("almarklein/timetagger adapter configured")
else:
    _logger.debug("almarklein/timetagger adapter not configured")
