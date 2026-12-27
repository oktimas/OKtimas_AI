"""tobiasahlin/serpbear integration for OKTIMAS.

tobiasahlin/serpbear (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tobiasahlin/serpbear

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TOBIASAHLIN_SERPBEAR_URL',)
_TOBIASAHLIN_SERPBEAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TOBIASAHLIN_SERPBEAR_ENDPOINT = _val
        break
_TOBIASAHLIN_SERPBEAR_AVAILABLE = bool(_TOBIASAHLIN_SERPBEAR_ENDPOINT)
_TOBIASAHLIN_SERPBEAR_IMPORT_ERROR = None if _TOBIASAHLIN_SERPBEAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tobiasahlin/serpbear adapter"
)


_logger = logging.getLogger("oktimas.tobiasahlin_serpbear")


def is_tobiasahlin_serpbear_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TOBIASAHLIN_SERPBEAR_AVAILABLE


def tobiasahlin_serpbear_memory_add(text: str, namespace: str = "tobiasahlin_serpbear") -> str:
    """Store a note in the OKTIMAS memory layer under the tobiasahlin/serpbear namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tobiasahlin_serpbear_memory_search(query: str, namespace: str = "tobiasahlin_serpbear", k: int = 3) -> list:
    """Search OKTIMAS memory for tobiasahlin/serpbear notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tobiasahlin_serpbear_get_info() -> dict:
    """Return tobiasahlin/serpbear integration info for discovery/registry."""
    return {
        "name": "tobiasahlin/serpbear",
        "repo": "https://github.com/tobiasahlin/serpbear",
        "license": "unverified",
        "kind": "adapter",
        "available": _TOBIASAHLIN_SERPBEAR_AVAILABLE,
        "load_error": _TOBIASAHLIN_SERPBEAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tobiasahlin_serpbear_available",
            "tobiasahlin_serpbear_memory_add",
            "tobiasahlin_serpbear_memory_search",
        ],
    }


__all__ = [
    "is_tobiasahlin_serpbear_available",
    "tobiasahlin_serpbear_memory_add",
    "tobiasahlin_serpbear_memory_search",
    "tobiasahlin_serpbear_get_info",
]

if _TOBIASAHLIN_SERPBEAR_AVAILABLE:
    _logger.info("tobiasahlin/serpbear adapter configured")
else:
    _logger.debug("tobiasahlin/serpbear adapter not configured")
