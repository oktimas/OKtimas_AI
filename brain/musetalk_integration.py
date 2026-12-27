"""MuseTalk integration for OKTIMAS.

MuseTalk (unverified) [582] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TMElyralab/MuseTalk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MUSETALK_URL',)
_MUSETALK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MUSETALK_ENDPOINT = _val
        break
_MUSETALK_AVAILABLE = bool(_MUSETALK_ENDPOINT)
_MUSETALK_IMPORT_ERROR = None if _MUSETALK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MuseTalk adapter"
)


_logger = logging.getLogger("oktimas.musetalk")


def is_musetalk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MUSETALK_AVAILABLE


def musetalk_memory_add(text: str, namespace: str = "musetalk") -> str:
    """Store a note in the OKTIMAS memory layer under the MuseTalk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def musetalk_memory_search(query: str, namespace: str = "musetalk", k: int = 3) -> list:
    """Search OKTIMAS memory for MuseTalk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def musetalk_get_info() -> dict:
    """Return MuseTalk integration info for discovery/registry."""
    return {
        "name": "MuseTalk",
        "repo": "https://github.com/TMElyralab/MuseTalk",
        "license": "unverified",
        "kind": "adapter",
        "available": _MUSETALK_AVAILABLE,
        "load_error": _MUSETALK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_musetalk_available",
            "musetalk_memory_add",
            "musetalk_memory_search",
        ],
    }


__all__ = [
    "is_musetalk_available",
    "musetalk_memory_add",
    "musetalk_memory_search",
    "musetalk_get_info",
]

if _MUSETALK_AVAILABLE:
    _logger.info("MuseTalk adapter configured")
else:
    _logger.debug("MuseTalk adapter not configured")
