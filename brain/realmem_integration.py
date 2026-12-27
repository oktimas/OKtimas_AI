"""RealMem integration for OKTIMAS.

RealMem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/avatarmemory/realmembench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REALMEM_URL',)
_REALMEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REALMEM_ENDPOINT = _val
        break
_REALMEM_AVAILABLE = bool(_REALMEM_ENDPOINT)
_REALMEM_IMPORT_ERROR = None if _REALMEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RealMem adapter"
)


_logger = logging.getLogger("oktimas.realmem")


def is_realmem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REALMEM_AVAILABLE


def realmem_memory_add(text: str, namespace: str = "realmem") -> str:
    """Store a note in the OKTIMAS memory layer under the RealMem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def realmem_memory_search(query: str, namespace: str = "realmem", k: int = 3) -> list:
    """Search OKTIMAS memory for RealMem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def realmem_get_info() -> dict:
    """Return RealMem integration info for discovery/registry."""
    return {
        "name": "RealMem",
        "repo": "https://github.com/avatarmemory/realmembench",
        "license": "unverified",
        "kind": "adapter",
        "available": _REALMEM_AVAILABLE,
        "load_error": _REALMEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_realmem_available",
            "realmem_memory_add",
            "realmem_memory_search",
        ],
    }


__all__ = [
    "is_realmem_available",
    "realmem_memory_add",
    "realmem_memory_search",
    "realmem_get_info",
]

if _REALMEM_AVAILABLE:
    _logger.info("RealMem adapter configured")
else:
    _logger.debug("RealMem adapter not configured")
