"""Horizon integration for OKTIMAS.

Horizon (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Thysrael/Horizon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HORIZON_URL',)
_HORIZON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HORIZON_ENDPOINT = _val
        break
_HORIZON_AVAILABLE = bool(_HORIZON_ENDPOINT)
_HORIZON_IMPORT_ERROR = None if _HORIZON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Horizon adapter"
)


_logger = logging.getLogger("oktimas.horizon")


def is_horizon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HORIZON_AVAILABLE


def horizon_memory_add(text: str, namespace: str = "horizon") -> str:
    """Store a note in the OKTIMAS memory layer under the Horizon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def horizon_memory_search(query: str, namespace: str = "horizon", k: int = 3) -> list:
    """Search OKTIMAS memory for Horizon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def horizon_get_info() -> dict:
    """Return Horizon integration info for discovery/registry."""
    return {
        "name": "Horizon",
        "repo": "https://github.com/Thysrael/Horizon",
        "license": "unverified",
        "kind": "adapter",
        "available": _HORIZON_AVAILABLE,
        "load_error": _HORIZON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_horizon_available",
            "horizon_memory_add",
            "horizon_memory_search",
        ],
    }


__all__ = [
    "is_horizon_available",
    "horizon_memory_add",
    "horizon_memory_search",
    "horizon_get_info",
]

if _HORIZON_AVAILABLE:
    _logger.info("Horizon adapter configured")
else:
    _logger.debug("Horizon adapter not configured")
