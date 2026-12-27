"""Mano-P integration for OKTIMAS.

Mano-P (Apache-2.0) [111] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Mininglamp-AI/Mano-P

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MANO_P_URL',)
_MANO_P_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MANO_P_ENDPOINT = _val
        break
_MANO_P_AVAILABLE = bool(_MANO_P_ENDPOINT)
_MANO_P_IMPORT_ERROR = None if _MANO_P_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mano-P adapter"
)


_logger = logging.getLogger("oktimas.mano_p")


def is_mano_p_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MANO_P_AVAILABLE


def mano_p_memory_add(text: str, namespace: str = "mano_p") -> str:
    """Store a note in the OKTIMAS memory layer under the Mano-P namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mano_p_memory_search(query: str, namespace: str = "mano_p", k: int = 3) -> list:
    """Search OKTIMAS memory for Mano-P notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mano_p_get_info() -> dict:
    """Return Mano-P integration info for discovery/registry."""
    return {
        "name": "Mano-P",
        "repo": "https://github.com/Mininglamp-AI/Mano-P",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _MANO_P_AVAILABLE,
        "load_error": _MANO_P_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mano_p_available",
            "mano_p_memory_add",
            "mano_p_memory_search",
        ],
    }


__all__ = [
    "is_mano_p_available",
    "mano_p_memory_add",
    "mano_p_memory_search",
    "mano_p_get_info",
]

if _MANO_P_AVAILABLE:
    _logger.info("Mano-P adapter configured")
else:
    _logger.debug("Mano-P adapter not configured")
