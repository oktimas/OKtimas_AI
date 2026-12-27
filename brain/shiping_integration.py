"""shiping integration for OKTIMAS.

shiping (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ooboqoo/shiping

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SHIPING_URL',)
_SHIPING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHIPING_ENDPOINT = _val
        break
_SHIPING_AVAILABLE = bool(_SHIPING_ENDPOINT)
_SHIPING_IMPORT_ERROR = None if _SHIPING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the shiping adapter"
)


_logger = logging.getLogger("oktimas.shiping")


def is_shiping_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHIPING_AVAILABLE


def shiping_memory_add(text: str, namespace: str = "shiping") -> str:
    """Store a note in the OKTIMAS memory layer under the shiping namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def shiping_memory_search(query: str, namespace: str = "shiping", k: int = 3) -> list:
    """Search OKTIMAS memory for shiping notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def shiping_get_info() -> dict:
    """Return shiping integration info for discovery/registry."""
    return {
        "name": "shiping",
        "repo": "https://github.com/ooboqoo/shiping",
        "license": "unverified",
        "kind": "adapter",
        "available": _SHIPING_AVAILABLE,
        "load_error": _SHIPING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_shiping_available",
            "shiping_memory_add",
            "shiping_memory_search",
        ],
    }


__all__ = [
    "is_shiping_available",
    "shiping_memory_add",
    "shiping_memory_search",
    "shiping_get_info",
]

if _SHIPING_AVAILABLE:
    _logger.info("shiping adapter configured")
else:
    _logger.debug("shiping adapter not configured")
