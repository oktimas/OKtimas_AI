"""Memory-Fabric integration for OKTIMAS.

Memory-Fabric (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/daiguangze/memory-fabric

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMORY_FABRIC_URL',)
_MEMORY_FABRIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMORY_FABRIC_ENDPOINT = _val
        break
_MEMORY_FABRIC_AVAILABLE = bool(_MEMORY_FABRIC_ENDPOINT)
_MEMORY_FABRIC_IMPORT_ERROR = None if _MEMORY_FABRIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Memory-Fabric adapter"
)


_logger = logging.getLogger("oktimas.memory_fabric")


def is_memory_fabric_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMORY_FABRIC_AVAILABLE


def memory_fabric_memory_add(text: str, namespace: str = "memory_fabric") -> str:
    """Store a note in the OKTIMAS memory layer under the Memory-Fabric namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memory_fabric_memory_search(query: str, namespace: str = "memory_fabric", k: int = 3) -> list:
    """Search OKTIMAS memory for Memory-Fabric notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memory_fabric_get_info() -> dict:
    """Return Memory-Fabric integration info for discovery/registry."""
    return {
        "name": "Memory-Fabric",
        "repo": "https://github.com/daiguangze/memory-fabric",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEMORY_FABRIC_AVAILABLE,
        "load_error": _MEMORY_FABRIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memory_fabric_available",
            "memory_fabric_memory_add",
            "memory_fabric_memory_search",
        ],
    }


__all__ = [
    "is_memory_fabric_available",
    "memory_fabric_memory_add",
    "memory_fabric_memory_search",
    "memory_fabric_get_info",
]

if _MEMORY_FABRIC_AVAILABLE:
    _logger.info("Memory-Fabric adapter configured")
else:
    _logger.debug("Memory-Fabric adapter not configured")
