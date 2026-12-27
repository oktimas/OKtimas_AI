"""omlx integration for OKTIMAS.

omlx (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jundot/omlx

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OMLX_URL',)
_OMLX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OMLX_ENDPOINT = _val
        break
_OMLX_AVAILABLE = bool(_OMLX_ENDPOINT)
_OMLX_IMPORT_ERROR = None if _OMLX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the omlx adapter"
)


_logger = logging.getLogger("oktimas.omlx")


def is_omlx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OMLX_AVAILABLE


def omlx_memory_add(text: str, namespace: str = "omlx") -> str:
    """Store a note in the OKTIMAS memory layer under the omlx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def omlx_memory_search(query: str, namespace: str = "omlx", k: int = 3) -> list:
    """Search OKTIMAS memory for omlx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def omlx_get_info() -> dict:
    """Return omlx integration info for discovery/registry."""
    return {
        "name": "omlx",
        "repo": "https://github.com/jundot/omlx",
        "license": "unverified",
        "kind": "adapter",
        "available": _OMLX_AVAILABLE,
        "load_error": _OMLX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_omlx_available",
            "omlx_memory_add",
            "omlx_memory_search",
        ],
    }


__all__ = [
    "is_omlx_available",
    "omlx_memory_add",
    "omlx_memory_search",
    "omlx_get_info",
]

if _OMLX_AVAILABLE:
    _logger.info("omlx adapter configured")
else:
    _logger.debug("omlx adapter not configured")
