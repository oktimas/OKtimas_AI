"""soywod/himalaya integration for OKTIMAS.

soywod/himalaya (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/soywod/himalaya

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SOYWOD_HIMALAYA_URL',)
_SOYWOD_HIMALAYA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOYWOD_HIMALAYA_ENDPOINT = _val
        break
_SOYWOD_HIMALAYA_AVAILABLE = bool(_SOYWOD_HIMALAYA_ENDPOINT)
_SOYWOD_HIMALAYA_IMPORT_ERROR = None if _SOYWOD_HIMALAYA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the soywod/himalaya adapter"
)


_logger = logging.getLogger("oktimas.soywod_himalaya")


def is_soywod_himalaya_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOYWOD_HIMALAYA_AVAILABLE


def soywod_himalaya_memory_add(text: str, namespace: str = "soywod_himalaya") -> str:
    """Store a note in the OKTIMAS memory layer under the soywod/himalaya namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def soywod_himalaya_memory_search(query: str, namespace: str = "soywod_himalaya", k: int = 3) -> list:
    """Search OKTIMAS memory for soywod/himalaya notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def soywod_himalaya_get_info() -> dict:
    """Return soywod/himalaya integration info for discovery/registry."""
    return {
        "name": "soywod/himalaya",
        "repo": "https://github.com/soywod/himalaya",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOYWOD_HIMALAYA_AVAILABLE,
        "load_error": _SOYWOD_HIMALAYA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_soywod_himalaya_available",
            "soywod_himalaya_memory_add",
            "soywod_himalaya_memory_search",
        ],
    }


__all__ = [
    "is_soywod_himalaya_available",
    "soywod_himalaya_memory_add",
    "soywod_himalaya_memory_search",
    "soywod_himalaya_get_info",
]

if _SOYWOD_HIMALAYA_AVAILABLE:
    _logger.info("soywod/himalaya adapter configured")
else:
    _logger.debug("soywod/himalaya adapter not configured")
