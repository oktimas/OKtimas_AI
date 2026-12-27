"""dlib integration for OKTIMAS.

dlib (Boost Software License) [175] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/davisking/dlib

License: Boost Software License. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DLIB_URL',)
_DLIB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DLIB_ENDPOINT = _val
        break
_DLIB_AVAILABLE = bool(_DLIB_ENDPOINT)
_DLIB_IMPORT_ERROR = None if _DLIB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dlib adapter"
)


_logger = logging.getLogger("oktimas.dlib")


def is_dlib_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DLIB_AVAILABLE


def dlib_memory_add(text: str, namespace: str = "dlib") -> str:
    """Store a note in the OKTIMAS memory layer under the dlib namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dlib_memory_search(query: str, namespace: str = "dlib", k: int = 3) -> list:
    """Search OKTIMAS memory for dlib notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dlib_get_info() -> dict:
    """Return dlib integration info for discovery/registry."""
    return {
        "name": "dlib",
        "repo": "https://github.com/davisking/dlib",
        "license": "Boost Software License",
        "kind": "adapter",
        "available": _DLIB_AVAILABLE,
        "load_error": _DLIB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dlib_available",
            "dlib_memory_add",
            "dlib_memory_search",
        ],
    }


__all__ = [
    "is_dlib_available",
    "dlib_memory_add",
    "dlib_memory_search",
    "dlib_get_info",
]

if _DLIB_AVAILABLE:
    _logger.info("dlib adapter configured")
else:
    _logger.debug("dlib adapter not configured")
