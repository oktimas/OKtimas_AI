"""astryx integration for OKTIMAS.

astryx (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/meta/astryx

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ASTRYX_URL',)
_ASTRYX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ASTRYX_ENDPOINT = _val
        break
_ASTRYX_AVAILABLE = bool(_ASTRYX_ENDPOINT)
_ASTRYX_IMPORT_ERROR = None if _ASTRYX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the astryx adapter"
)


_logger = logging.getLogger("oktimas.astryx")


def is_astryx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ASTRYX_AVAILABLE


def astryx_memory_add(text: str, namespace: str = "astryx") -> str:
    """Store a note in the OKTIMAS memory layer under the astryx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def astryx_memory_search(query: str, namespace: str = "astryx", k: int = 3) -> list:
    """Search OKTIMAS memory for astryx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def astryx_get_info() -> dict:
    """Return astryx integration info for discovery/registry."""
    return {
        "name": "astryx",
        "repo": "https://github.com/meta/astryx",
        "license": "unverified",
        "kind": "adapter",
        "available": _ASTRYX_AVAILABLE,
        "load_error": _ASTRYX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_astryx_available",
            "astryx_memory_add",
            "astryx_memory_search",
        ],
    }


__all__ = [
    "is_astryx_available",
    "astryx_memory_add",
    "astryx_memory_search",
    "astryx_get_info",
]

if _ASTRYX_AVAILABLE:
    _logger.info("astryx adapter configured")
else:
    _logger.debug("astryx adapter not configured")
