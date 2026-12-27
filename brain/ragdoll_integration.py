"""Ragdoll integration for OKTIMAS.

Ragdoll (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bennyschmidt/ragdoll

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAGDOLL_URL',)
_RAGDOLL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAGDOLL_ENDPOINT = _val
        break
_RAGDOLL_AVAILABLE = bool(_RAGDOLL_ENDPOINT)
_RAGDOLL_IMPORT_ERROR = None if _RAGDOLL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ragdoll adapter"
)


_logger = logging.getLogger("oktimas.ragdoll")


def is_ragdoll_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAGDOLL_AVAILABLE


def ragdoll_memory_add(text: str, namespace: str = "ragdoll") -> str:
    """Store a note in the OKTIMAS memory layer under the Ragdoll namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ragdoll_memory_search(query: str, namespace: str = "ragdoll", k: int = 3) -> list:
    """Search OKTIMAS memory for Ragdoll notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ragdoll_get_info() -> dict:
    """Return Ragdoll integration info for discovery/registry."""
    return {
        "name": "Ragdoll",
        "repo": "https://github.com/bennyschmidt/ragdoll",
        "license": "unverified",
        "kind": "adapter",
        "available": _RAGDOLL_AVAILABLE,
        "load_error": _RAGDOLL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ragdoll_available",
            "ragdoll_memory_add",
            "ragdoll_memory_search",
        ],
    }


__all__ = [
    "is_ragdoll_available",
    "ragdoll_memory_add",
    "ragdoll_memory_search",
    "ragdoll_get_info",
]

if _RAGDOLL_AVAILABLE:
    _logger.info("Ragdoll adapter configured")
else:
    _logger.debug("Ragdoll adapter not configured")
