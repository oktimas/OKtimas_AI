"""Kubo (IPFS) integration for OKTIMAS.

Kubo (IPFS) (unverified) [249] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ipfs/kubo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KUBO_IPFS_URL',)
_KUBO_IPFS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUBO_IPFS_ENDPOINT = _val
        break
_KUBO_IPFS_AVAILABLE = bool(_KUBO_IPFS_ENDPOINT)
_KUBO_IPFS_IMPORT_ERROR = None if _KUBO_IPFS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kubo (IPFS) adapter"
)


_logger = logging.getLogger("oktimas.kubo_ipfs")


def is_kubo_ipfs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUBO_IPFS_AVAILABLE


def kubo_ipfs_memory_add(text: str, namespace: str = "kubo_ipfs") -> str:
    """Store a note in the OKTIMAS memory layer under the Kubo (IPFS) namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kubo_ipfs_memory_search(query: str, namespace: str = "kubo_ipfs", k: int = 3) -> list:
    """Search OKTIMAS memory for Kubo (IPFS) notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kubo_ipfs_get_info() -> dict:
    """Return Kubo (IPFS) integration info for discovery/registry."""
    return {
        "name": "Kubo (IPFS)",
        "repo": "https://github.com/ipfs/kubo",
        "license": "unverified",
        "kind": "adapter",
        "available": _KUBO_IPFS_AVAILABLE,
        "load_error": _KUBO_IPFS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kubo_ipfs_available",
            "kubo_ipfs_memory_add",
            "kubo_ipfs_memory_search",
        ],
    }


__all__ = [
    "is_kubo_ipfs_available",
    "kubo_ipfs_memory_add",
    "kubo_ipfs_memory_search",
    "kubo_ipfs_get_info",
]

if _KUBO_IPFS_AVAILABLE:
    _logger.info("Kubo (IPFS) adapter configured")
else:
    _logger.debug("Kubo (IPFS) adapter not configured")
