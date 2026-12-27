"""dmfs/opentasks integration for OKTIMAS.

dmfs/opentasks (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dmfs/opentasks

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DMFS_OPENTASKS_URL',)
_DMFS_OPENTASKS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DMFS_OPENTASKS_ENDPOINT = _val
        break
_DMFS_OPENTASKS_AVAILABLE = bool(_DMFS_OPENTASKS_ENDPOINT)
_DMFS_OPENTASKS_IMPORT_ERROR = None if _DMFS_OPENTASKS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dmfs/opentasks adapter"
)


_logger = logging.getLogger("oktimas.dmfs_opentasks")


def is_dmfs_opentasks_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DMFS_OPENTASKS_AVAILABLE


def dmfs_opentasks_memory_add(text: str, namespace: str = "dmfs_opentasks") -> str:
    """Store a note in the OKTIMAS memory layer under the dmfs/opentasks namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dmfs_opentasks_memory_search(query: str, namespace: str = "dmfs_opentasks", k: int = 3) -> list:
    """Search OKTIMAS memory for dmfs/opentasks notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dmfs_opentasks_get_info() -> dict:
    """Return dmfs/opentasks integration info for discovery/registry."""
    return {
        "name": "dmfs/opentasks",
        "repo": "https://github.com/dmfs/opentasks",
        "license": "unverified",
        "kind": "adapter",
        "available": _DMFS_OPENTASKS_AVAILABLE,
        "load_error": _DMFS_OPENTASKS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dmfs_opentasks_available",
            "dmfs_opentasks_memory_add",
            "dmfs_opentasks_memory_search",
        ],
    }


__all__ = [
    "is_dmfs_opentasks_available",
    "dmfs_opentasks_memory_add",
    "dmfs_opentasks_memory_search",
    "dmfs_opentasks_get_info",
]

if _DMFS_OPENTASKS_AVAILABLE:
    _logger.info("dmfs/opentasks adapter configured")
else:
    _logger.debug("dmfs/opentasks adapter not configured")
