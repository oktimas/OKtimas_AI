"""HMS integration for OKTIMAS.

HMS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Shadow-Weave/HMS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HMS_URL',)
_HMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HMS_ENDPOINT = _val
        break
_HMS_AVAILABLE = bool(_HMS_ENDPOINT)
_HMS_IMPORT_ERROR = None if _HMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HMS adapter"
)


_logger = logging.getLogger("oktimas.hms")


def is_hms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HMS_AVAILABLE


def hms_memory_add(text: str, namespace: str = "hms") -> str:
    """Store a note in the OKTIMAS memory layer under the HMS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hms_memory_search(query: str, namespace: str = "hms", k: int = 3) -> list:
    """Search OKTIMAS memory for HMS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hms_get_info() -> dict:
    """Return HMS integration info for discovery/registry."""
    return {
        "name": "HMS",
        "repo": "https://github.com/Shadow-Weave/HMS",
        "license": "unverified",
        "kind": "adapter",
        "available": _HMS_AVAILABLE,
        "load_error": _HMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hms_available",
            "hms_memory_add",
            "hms_memory_search",
        ],
    }


__all__ = [
    "is_hms_available",
    "hms_memory_add",
    "hms_memory_search",
    "hms_get_info",
]

if _HMS_AVAILABLE:
    _logger.info("HMS adapter configured")
else:
    _logger.debug("HMS adapter not configured")
