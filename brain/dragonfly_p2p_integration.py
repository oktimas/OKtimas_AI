"""Dragonfly P2P integration for OKTIMAS.

Dragonfly P2P (unverified) [390] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dragonflyoss/dragonfly

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DRAGONFLY_P2P_URL',)
_DRAGONFLY_P2P_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DRAGONFLY_P2P_ENDPOINT = _val
        break
_DRAGONFLY_P2P_AVAILABLE = bool(_DRAGONFLY_P2P_ENDPOINT)
_DRAGONFLY_P2P_IMPORT_ERROR = None if _DRAGONFLY_P2P_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dragonfly P2P adapter"
)


_logger = logging.getLogger("oktimas.dragonfly_p2p")


def is_dragonfly_p2p_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DRAGONFLY_P2P_AVAILABLE


def dragonfly_p2p_memory_add(text: str, namespace: str = "dragonfly_p2p") -> str:
    """Store a note in the OKTIMAS memory layer under the Dragonfly P2P namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dragonfly_p2p_memory_search(query: str, namespace: str = "dragonfly_p2p", k: int = 3) -> list:
    """Search OKTIMAS memory for Dragonfly P2P notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dragonfly_p2p_get_info() -> dict:
    """Return Dragonfly P2P integration info for discovery/registry."""
    return {
        "name": "Dragonfly P2P",
        "repo": "https://github.com/dragonflyoss/dragonfly",
        "license": "unverified",
        "kind": "adapter",
        "available": _DRAGONFLY_P2P_AVAILABLE,
        "load_error": _DRAGONFLY_P2P_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dragonfly_p2p_available",
            "dragonfly_p2p_memory_add",
            "dragonfly_p2p_memory_search",
        ],
    }


__all__ = [
    "is_dragonfly_p2p_available",
    "dragonfly_p2p_memory_add",
    "dragonfly_p2p_memory_search",
    "dragonfly_p2p_get_info",
]

if _DRAGONFLY_P2P_AVAILABLE:
    _logger.info("Dragonfly P2P adapter configured")
else:
    _logger.debug("Dragonfly P2P adapter not configured")
