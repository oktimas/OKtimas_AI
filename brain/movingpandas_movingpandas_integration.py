"""movingpandas/movingpandas integration for OKTIMAS.

movingpandas/movingpandas (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/movingpandas/movingpandas

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOVINGPANDAS_MOVINGPANDAS_URL',)
_MOVINGPANDAS_MOVINGPANDAS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOVINGPANDAS_MOVINGPANDAS_ENDPOINT = _val
        break
_MOVINGPANDAS_MOVINGPANDAS_AVAILABLE = bool(_MOVINGPANDAS_MOVINGPANDAS_ENDPOINT)
_MOVINGPANDAS_MOVINGPANDAS_IMPORT_ERROR = None if _MOVINGPANDAS_MOVINGPANDAS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the movingpandas/movingpandas adapter"
)


_logger = logging.getLogger("oktimas.movingpandas_movingpandas")


def is_movingpandas_movingpandas_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOVINGPANDAS_MOVINGPANDAS_AVAILABLE


def movingpandas_movingpandas_memory_add(text: str, namespace: str = "movingpandas_movingpandas") -> str:
    """Store a note in the OKTIMAS memory layer under the movingpandas/movingpandas namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def movingpandas_movingpandas_memory_search(query: str, namespace: str = "movingpandas_movingpandas", k: int = 3) -> list:
    """Search OKTIMAS memory for movingpandas/movingpandas notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def movingpandas_movingpandas_get_info() -> dict:
    """Return movingpandas/movingpandas integration info for discovery/registry."""
    return {
        "name": "movingpandas/movingpandas",
        "repo": "https://github.com/movingpandas/movingpandas",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOVINGPANDAS_MOVINGPANDAS_AVAILABLE,
        "load_error": _MOVINGPANDAS_MOVINGPANDAS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_movingpandas_movingpandas_available",
            "movingpandas_movingpandas_memory_add",
            "movingpandas_movingpandas_memory_search",
        ],
    }


__all__ = [
    "is_movingpandas_movingpandas_available",
    "movingpandas_movingpandas_memory_add",
    "movingpandas_movingpandas_memory_search",
    "movingpandas_movingpandas_get_info",
]

if _MOVINGPANDAS_MOVINGPANDAS_AVAILABLE:
    _logger.info("movingpandas/movingpandas adapter configured")
else:
    _logger.debug("movingpandas/movingpandas adapter not configured")
