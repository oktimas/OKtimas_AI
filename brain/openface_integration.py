"""openface integration for OKTIMAS.

openface (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cmusatyalab/openface

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENFACE_URL',)
_OPENFACE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENFACE_ENDPOINT = _val
        break
_OPENFACE_AVAILABLE = bool(_OPENFACE_ENDPOINT)
_OPENFACE_IMPORT_ERROR = None if _OPENFACE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openface adapter"
)


_logger = logging.getLogger("oktimas.openface")


def is_openface_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENFACE_AVAILABLE


def openface_memory_add(text: str, namespace: str = "openface") -> str:
    """Store a note in the OKTIMAS memory layer under the openface namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openface_memory_search(query: str, namespace: str = "openface", k: int = 3) -> list:
    """Search OKTIMAS memory for openface notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openface_get_info() -> dict:
    """Return openface integration info for discovery/registry."""
    return {
        "name": "openface",
        "repo": "https://github.com/cmusatyalab/openface",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENFACE_AVAILABLE,
        "load_error": _OPENFACE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openface_available",
            "openface_memory_add",
            "openface_memory_search",
        ],
    }


__all__ = [
    "is_openface_available",
    "openface_memory_add",
    "openface_memory_search",
    "openface_get_info",
]

if _OPENFACE_AVAILABLE:
    _logger.info("openface adapter configured")
else:
    _logger.debug("openface adapter not configured")
