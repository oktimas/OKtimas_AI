"""AiderSync-Memory integration for OKTIMAS.

AiderSync-Memory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zkzWilliamzhou/aidersync-memory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AIDERSYNC_MEMORY_URL',)
_AIDERSYNC_MEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AIDERSYNC_MEMORY_ENDPOINT = _val
        break
_AIDERSYNC_MEMORY_AVAILABLE = bool(_AIDERSYNC_MEMORY_ENDPOINT)
_AIDERSYNC_MEMORY_IMPORT_ERROR = None if _AIDERSYNC_MEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AiderSync-Memory adapter"
)


_logger = logging.getLogger("oktimas.aidersync_memory")


def is_aidersync_memory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AIDERSYNC_MEMORY_AVAILABLE


def aidersync_memory_memory_add(text: str, namespace: str = "aidersync_memory") -> str:
    """Store a note in the OKTIMAS memory layer under the AiderSync-Memory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aidersync_memory_memory_search(query: str, namespace: str = "aidersync_memory", k: int = 3) -> list:
    """Search OKTIMAS memory for AiderSync-Memory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aidersync_memory_get_info() -> dict:
    """Return AiderSync-Memory integration info for discovery/registry."""
    return {
        "name": "AiderSync-Memory",
        "repo": "https://github.com/zkzWilliamzhou/aidersync-memory",
        "license": "unverified",
        "kind": "adapter",
        "available": _AIDERSYNC_MEMORY_AVAILABLE,
        "load_error": _AIDERSYNC_MEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aidersync_memory_available",
            "aidersync_memory_memory_add",
            "aidersync_memory_memory_search",
        ],
    }


__all__ = [
    "is_aidersync_memory_available",
    "aidersync_memory_memory_add",
    "aidersync_memory_memory_search",
    "aidersync_memory_get_info",
]

if _AIDERSYNC_MEMORY_AVAILABLE:
    _logger.info("AiderSync-Memory adapter configured")
else:
    _logger.debug("AiderSync-Memory adapter not configured")
