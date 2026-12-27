"""Eclipse Ditto integration for OKTIMAS.

Eclipse Ditto (unverified) [794] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eclipse-ditto/ditto

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DITTO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DITTO_ENDPOINT = _val
        break
_DITTO_AVAILABLE = bool(_DITTO_ENDPOINT)
_DITTO_IMPORT_ERROR = None if _DITTO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Eclipse Ditto adapter"
)


_logger = logging.getLogger("oktimas.ditto")


def is_ditto_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DITTO_AVAILABLE


def ditto_memory_add(text: str, namespace: str = "ditto") -> str:
    """Store a note in the OKTIMAS memory layer under the Eclipse Ditto namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ditto_memory_search(query: str, namespace: str = "ditto", k: int = 3) -> list:
    """Search OKTIMAS memory for Eclipse Ditto notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ditto_get_info() -> dict:
    """Return Eclipse Ditto integration info for discovery/registry."""
    return {
        "name": "Eclipse Ditto",
        "repo": "https://github.com/eclipse-ditto/ditto",
        "license": "unverified",
        "kind": "adapter",
        "available": _DITTO_AVAILABLE,
        "load_error": _DITTO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ditto_available",
            "ditto_memory_add",
            "ditto_memory_search",
        ],
    }


__all__ = [
    "is_ditto_available",
    "ditto_memory_add",
    "ditto_memory_search",
    "ditto_get_info",
]

if _DITTO_AVAILABLE:
    _logger.info("Eclipse Ditto adapter configured")
else:
    _logger.debug("Eclipse Ditto adapter not configured")
