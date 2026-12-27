"""cua integration for OKTIMAS.

cua (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/trycua/cua

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRYCUA_CUA_URL',)
_TRYCUA_CUA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRYCUA_CUA_ENDPOINT = _val
        break
_TRYCUA_CUA_AVAILABLE = bool(_TRYCUA_CUA_ENDPOINT)
_TRYCUA_CUA_IMPORT_ERROR = None if _TRYCUA_CUA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cua adapter"
)


_logger = logging.getLogger("oktimas.trycua_cua")


def is_trycua_cua_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRYCUA_CUA_AVAILABLE


def trycua_cua_memory_add(text: str, namespace: str = "trycua_cua") -> str:
    """Store a note in the OKTIMAS memory layer under the cua namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trycua_cua_memory_search(query: str, namespace: str = "trycua_cua", k: int = 3) -> list:
    """Search OKTIMAS memory for cua notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trycua_cua_get_info() -> dict:
    """Return cua integration info for discovery/registry."""
    return {
        "name": "cua",
        "repo": "https://github.com/trycua/cua",
        "license": "MIT",
        "kind": "adapter",
        "available": _TRYCUA_CUA_AVAILABLE,
        "load_error": _TRYCUA_CUA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trycua_cua_available",
            "trycua_cua_memory_add",
            "trycua_cua_memory_search",
        ],
    }


__all__ = [
    "is_trycua_cua_available",
    "trycua_cua_memory_add",
    "trycua_cua_memory_search",
    "trycua_cua_get_info",
]

if _TRYCUA_CUA_AVAILABLE:
    _logger.info("cua adapter configured")
else:
    _logger.debug("cua adapter not configured")
