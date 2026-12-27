"""OpenCUA integration for OKTIMAS.

OpenCUA (unverified) [6] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xlang-ai/OpenCUA

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCUA_URL',)
_OPENCUA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCUA_ENDPOINT = _val
        break
_OPENCUA_AVAILABLE = bool(_OPENCUA_ENDPOINT)
_OPENCUA_IMPORT_ERROR = None if _OPENCUA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenCUA adapter"
)


_logger = logging.getLogger("oktimas.opencua")


def is_opencua_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCUA_AVAILABLE


def opencua_memory_add(text: str, namespace: str = "opencua") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCUA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencua_memory_search(query: str, namespace: str = "opencua", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCUA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencua_get_info() -> dict:
    """Return OpenCUA integration info for discovery/registry."""
    return {
        "name": "OpenCUA",
        "repo": "https://github.com/xlang-ai/OpenCUA",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCUA_AVAILABLE,
        "load_error": _OPENCUA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencua_available",
            "opencua_memory_add",
            "opencua_memory_search",
        ],
    }


__all__ = [
    "is_opencua_available",
    "opencua_memory_add",
    "opencua_memory_search",
    "opencua_get_info",
]

if _OPENCUA_AVAILABLE:
    _logger.info("OpenCUA adapter configured")
else:
    _logger.debug("OpenCUA adapter not configured")
