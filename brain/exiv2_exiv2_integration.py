"""Exiv2/exiv2 integration for OKTIMAS.

Exiv2/exiv2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Exiv2/exiv2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EXIV2_EXIV2_URL',)
_EXIV2_EXIV2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EXIV2_EXIV2_ENDPOINT = _val
        break
_EXIV2_EXIV2_AVAILABLE = bool(_EXIV2_EXIV2_ENDPOINT)
_EXIV2_EXIV2_IMPORT_ERROR = None if _EXIV2_EXIV2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Exiv2/exiv2 adapter"
)


_logger = logging.getLogger("oktimas.exiv2_exiv2")


def is_exiv2_exiv2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EXIV2_EXIV2_AVAILABLE


def exiv2_exiv2_memory_add(text: str, namespace: str = "exiv2_exiv2") -> str:
    """Store a note in the OKTIMAS memory layer under the Exiv2/exiv2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def exiv2_exiv2_memory_search(query: str, namespace: str = "exiv2_exiv2", k: int = 3) -> list:
    """Search OKTIMAS memory for Exiv2/exiv2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def exiv2_exiv2_get_info() -> dict:
    """Return Exiv2/exiv2 integration info for discovery/registry."""
    return {
        "name": "Exiv2/exiv2",
        "repo": "https://github.com/Exiv2/exiv2",
        "license": "unverified",
        "kind": "adapter",
        "available": _EXIV2_EXIV2_AVAILABLE,
        "load_error": _EXIV2_EXIV2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_exiv2_exiv2_available",
            "exiv2_exiv2_memory_add",
            "exiv2_exiv2_memory_search",
        ],
    }


__all__ = [
    "is_exiv2_exiv2_available",
    "exiv2_exiv2_memory_add",
    "exiv2_exiv2_memory_search",
    "exiv2_exiv2_get_info",
]

if _EXIV2_EXIV2_AVAILABLE:
    _logger.info("Exiv2/exiv2 adapter configured")
else:
    _logger.debug("Exiv2/exiv2 adapter not configured")
