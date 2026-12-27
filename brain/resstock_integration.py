"""NREL/resstock integration for OKTIMAS.

NREL/resstock (unverified) [1296] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NatLabRockies/resstock

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_RESSTOCK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RESSTOCK_ENDPOINT = _val
        break
_RESSTOCK_AVAILABLE = bool(_RESSTOCK_ENDPOINT)
_RESSTOCK_IMPORT_ERROR = None if _RESSTOCK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NREL/resstock adapter"
)


_logger = logging.getLogger("oktimas.resstock")


def is_resstock_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RESSTOCK_AVAILABLE


def resstock_memory_add(text: str, namespace: str = "resstock") -> str:
    """Store a note in the OKTIMAS memory layer under the NREL/resstock namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def resstock_memory_search(query: str, namespace: str = "resstock", k: int = 3) -> list:
    """Search OKTIMAS memory for NREL/resstock notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def resstock_get_info() -> dict:
    """Return NREL/resstock integration info for discovery/registry."""
    return {
        "name": "NREL/resstock",
        "repo": "https://github.com/NatLabRockies/resstock",
        "license": "unverified",
        "kind": "adapter",
        "available": _RESSTOCK_AVAILABLE,
        "load_error": _RESSTOCK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_resstock_available",
            "resstock_memory_add",
            "resstock_memory_search",
        ],
    }


__all__ = [
    "is_resstock_available",
    "resstock_memory_add",
    "resstock_memory_search",
    "resstock_get_info",
]

if _RESSTOCK_AVAILABLE:
    _logger.info("NREL/resstock adapter configured")
else:
    _logger.debug("NREL/resstock adapter not configured")
