"""nanobrowser integration for OKTIMAS.

nanobrowser (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nanobrowser/nanobrowser

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NANOBROWSER_NANOBROWSER_URL',)
_NANOBROWSER_NANOBROWSER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NANOBROWSER_NANOBROWSER_ENDPOINT = _val
        break
_NANOBROWSER_NANOBROWSER_AVAILABLE = bool(_NANOBROWSER_NANOBROWSER_ENDPOINT)
_NANOBROWSER_NANOBROWSER_IMPORT_ERROR = None if _NANOBROWSER_NANOBROWSER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nanobrowser adapter"
)


_logger = logging.getLogger("oktimas.nanobrowser_nanobrowser")


def is_nanobrowser_nanobrowser_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NANOBROWSER_NANOBROWSER_AVAILABLE


def nanobrowser_nanobrowser_memory_add(text: str, namespace: str = "nanobrowser_nanobrowser") -> str:
    """Store a note in the OKTIMAS memory layer under the nanobrowser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nanobrowser_nanobrowser_memory_search(query: str, namespace: str = "nanobrowser_nanobrowser", k: int = 3) -> list:
    """Search OKTIMAS memory for nanobrowser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nanobrowser_nanobrowser_get_info() -> dict:
    """Return nanobrowser integration info for discovery/registry."""
    return {
        "name": "nanobrowser",
        "repo": "https://github.com/nanobrowser/nanobrowser",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _NANOBROWSER_NANOBROWSER_AVAILABLE,
        "load_error": _NANOBROWSER_NANOBROWSER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nanobrowser_nanobrowser_available",
            "nanobrowser_nanobrowser_memory_add",
            "nanobrowser_nanobrowser_memory_search",
        ],
    }


__all__ = [
    "is_nanobrowser_nanobrowser_available",
    "nanobrowser_nanobrowser_memory_add",
    "nanobrowser_nanobrowser_memory_search",
    "nanobrowser_nanobrowser_get_info",
]

if _NANOBROWSER_NANOBROWSER_AVAILABLE:
    _logger.info("nanobrowser adapter configured")
else:
    _logger.debug("nanobrowser adapter not configured")
