"""seaweedfs integration for OKTIMAS.

seaweedfs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/seaweedfs/seaweedfs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SEAWEEDFS_URL',)
_SEAWEEDFS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SEAWEEDFS_ENDPOINT = _val
        break
_SEAWEEDFS_AVAILABLE = bool(_SEAWEEDFS_ENDPOINT)
_SEAWEEDFS_IMPORT_ERROR = None if _SEAWEEDFS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the seaweedfs adapter"
)


_logger = logging.getLogger("oktimas.seaweedfs")


def is_seaweedfs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SEAWEEDFS_AVAILABLE


def seaweedfs_memory_add(text: str, namespace: str = "seaweedfs") -> str:
    """Store a note in the OKTIMAS memory layer under the seaweedfs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def seaweedfs_memory_search(query: str, namespace: str = "seaweedfs", k: int = 3) -> list:
    """Search OKTIMAS memory for seaweedfs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def seaweedfs_get_info() -> dict:
    """Return seaweedfs integration info for discovery/registry."""
    return {
        "name": "seaweedfs",
        "repo": "https://github.com/seaweedfs/seaweedfs",
        "license": "unverified",
        "kind": "adapter",
        "available": _SEAWEEDFS_AVAILABLE,
        "load_error": _SEAWEEDFS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_seaweedfs_available",
            "seaweedfs_memory_add",
            "seaweedfs_memory_search",
        ],
    }


__all__ = [
    "is_seaweedfs_available",
    "seaweedfs_memory_add",
    "seaweedfs_memory_search",
    "seaweedfs_get_info",
]

if _SEAWEEDFS_AVAILABLE:
    _logger.info("seaweedfs adapter configured")
else:
    _logger.debug("seaweedfs adapter not configured")
