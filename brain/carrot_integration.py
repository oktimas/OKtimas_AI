"""carrot integration for OKTIMAS.

carrot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xx025/carrot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CARROT_URL',)
_CARROT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CARROT_ENDPOINT = _val
        break
_CARROT_AVAILABLE = bool(_CARROT_ENDPOINT)
_CARROT_IMPORT_ERROR = None if _CARROT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the carrot adapter"
)


_logger = logging.getLogger("oktimas.carrot")


def is_carrot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CARROT_AVAILABLE


def carrot_memory_add(text: str, namespace: str = "carrot") -> str:
    """Store a note in the OKTIMAS memory layer under the carrot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def carrot_memory_search(query: str, namespace: str = "carrot", k: int = 3) -> list:
    """Search OKTIMAS memory for carrot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def carrot_get_info() -> dict:
    """Return carrot integration info for discovery/registry."""
    return {
        "name": "carrot",
        "repo": "https://github.com/xx025/carrot",
        "license": "unverified",
        "kind": "adapter",
        "available": _CARROT_AVAILABLE,
        "load_error": _CARROT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_carrot_available",
            "carrot_memory_add",
            "carrot_memory_search",
        ],
    }


__all__ = [
    "is_carrot_available",
    "carrot_memory_add",
    "carrot_memory_search",
    "carrot_get_info",
]

if _CARROT_AVAILABLE:
    _logger.info("carrot adapter configured")
else:
    _logger.debug("carrot adapter not configured")
