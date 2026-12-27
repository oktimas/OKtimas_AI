"""ruflo integration for OKTIMAS.

ruflo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ruvnet/ruflo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUFLO_URL',)
_RUFLO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUFLO_ENDPOINT = _val
        break
_RUFLO_AVAILABLE = bool(_RUFLO_ENDPOINT)
_RUFLO_IMPORT_ERROR = None if _RUFLO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ruflo adapter"
)


_logger = logging.getLogger("oktimas.ruflo")


def is_ruflo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUFLO_AVAILABLE


def ruflo_memory_add(text: str, namespace: str = "ruflo") -> str:
    """Store a note in the OKTIMAS memory layer under the ruflo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ruflo_memory_search(query: str, namespace: str = "ruflo", k: int = 3) -> list:
    """Search OKTIMAS memory for ruflo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ruflo_get_info() -> dict:
    """Return ruflo integration info for discovery/registry."""
    return {
        "name": "ruflo",
        "repo": "https://github.com/ruvnet/ruflo",
        "license": "unverified",
        "kind": "adapter",
        "available": _RUFLO_AVAILABLE,
        "load_error": _RUFLO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ruflo_available",
            "ruflo_memory_add",
            "ruflo_memory_search",
        ],
    }


__all__ = [
    "is_ruflo_available",
    "ruflo_memory_add",
    "ruflo_memory_search",
    "ruflo_get_info",
]

if _RUFLO_AVAILABLE:
    _logger.info("ruflo adapter configured")
else:
    _logger.debug("ruflo adapter not configured")
