"""OpenCursor integration for OKTIMAS.

OpenCursor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pawanosman/opencursor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCURSOR_URL',)
_OPENCURSOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCURSOR_ENDPOINT = _val
        break
_OPENCURSOR_AVAILABLE = bool(_OPENCURSOR_ENDPOINT)
_OPENCURSOR_IMPORT_ERROR = None if _OPENCURSOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenCursor adapter"
)


_logger = logging.getLogger("oktimas.opencursor")


def is_opencursor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCURSOR_AVAILABLE


def opencursor_memory_add(text: str, namespace: str = "opencursor") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCursor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencursor_memory_search(query: str, namespace: str = "opencursor", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCursor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencursor_get_info() -> dict:
    """Return OpenCursor integration info for discovery/registry."""
    return {
        "name": "OpenCursor",
        "repo": "https://github.com/pawanosman/opencursor",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCURSOR_AVAILABLE,
        "load_error": _OPENCURSOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencursor_available",
            "opencursor_memory_add",
            "opencursor_memory_search",
        ],
    }


__all__ = [
    "is_opencursor_available",
    "opencursor_memory_add",
    "opencursor_memory_search",
    "opencursor_get_info",
]

if _OPENCURSOR_AVAILABLE:
    _logger.info("OpenCursor adapter configured")
else:
    _logger.debug("OpenCursor adapter not configured")
