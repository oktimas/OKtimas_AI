"""TuriX-CUA integration for OKTIMAS.

TuriX-CUA (MIT) [106] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TurixAI/TuriX-CUA

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TURIX_CUA_URL',)
_TURIX_CUA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TURIX_CUA_ENDPOINT = _val
        break
_TURIX_CUA_AVAILABLE = bool(_TURIX_CUA_ENDPOINT)
_TURIX_CUA_IMPORT_ERROR = None if _TURIX_CUA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TuriX-CUA adapter"
)


_logger = logging.getLogger("oktimas.turix_cua")


def is_turix_cua_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TURIX_CUA_AVAILABLE


def turix_cua_memory_add(text: str, namespace: str = "turix_cua") -> str:
    """Store a note in the OKTIMAS memory layer under the TuriX-CUA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def turix_cua_memory_search(query: str, namespace: str = "turix_cua", k: int = 3) -> list:
    """Search OKTIMAS memory for TuriX-CUA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def turix_cua_get_info() -> dict:
    """Return TuriX-CUA integration info for discovery/registry."""
    return {
        "name": "TuriX-CUA",
        "repo": "https://github.com/TurixAI/TuriX-CUA",
        "license": "MIT",
        "kind": "adapter",
        "available": _TURIX_CUA_AVAILABLE,
        "load_error": _TURIX_CUA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_turix_cua_available",
            "turix_cua_memory_add",
            "turix_cua_memory_search",
        ],
    }


__all__ = [
    "is_turix_cua_available",
    "turix_cua_memory_add",
    "turix_cua_memory_search",
    "turix_cua_get_info",
]

if _TURIX_CUA_AVAILABLE:
    _logger.info("TuriX-CUA adapter configured")
else:
    _logger.debug("TuriX-CUA adapter not configured")
