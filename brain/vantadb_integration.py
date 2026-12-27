"""VantaDB integration for OKTIMAS.

VantaDB (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nerophsoftwares/VantaDB

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VANTADB_URL',)
_VANTADB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VANTADB_ENDPOINT = _val
        break
_VANTADB_AVAILABLE = bool(_VANTADB_ENDPOINT)
_VANTADB_IMPORT_ERROR = None if _VANTADB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VantaDB adapter"
)


_logger = logging.getLogger("oktimas.vantadb")


def is_vantadb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VANTADB_AVAILABLE


def vantadb_memory_add(text: str, namespace: str = "vantadb") -> str:
    """Store a note in the OKTIMAS memory layer under the VantaDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vantadb_memory_search(query: str, namespace: str = "vantadb", k: int = 3) -> list:
    """Search OKTIMAS memory for VantaDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vantadb_get_info() -> dict:
    """Return VantaDB integration info for discovery/registry."""
    return {
        "name": "VantaDB",
        "repo": "https://github.com/nerophsoftwares/VantaDB",
        "license": "unverified",
        "kind": "adapter",
        "available": _VANTADB_AVAILABLE,
        "load_error": _VANTADB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vantadb_available",
            "vantadb_memory_add",
            "vantadb_memory_search",
        ],
    }


__all__ = [
    "is_vantadb_available",
    "vantadb_memory_add",
    "vantadb_memory_search",
    "vantadb_get_info",
]

if _VANTADB_AVAILABLE:
    _logger.info("VantaDB adapter configured")
else:
    _logger.debug("VantaDB adapter not configured")
