"""tRPC integration for OKTIMAS.

tRPC (unverified) [501] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/trpc/trpc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TRPC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRPC_ENDPOINT = _val
        break
_TRPC_AVAILABLE = bool(_TRPC_ENDPOINT)
_TRPC_IMPORT_ERROR = None if _TRPC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tRPC adapter"
)


_logger = logging.getLogger("oktimas.trpc")


def is_trpc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRPC_AVAILABLE


def trpc_memory_add(text: str, namespace: str = "trpc") -> str:
    """Store a note in the OKTIMAS memory layer under the tRPC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trpc_memory_search(query: str, namespace: str = "trpc", k: int = 3) -> list:
    """Search OKTIMAS memory for tRPC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trpc_get_info() -> dict:
    """Return tRPC integration info for discovery/registry."""
    return {
        "name": "tRPC",
        "repo": "https://github.com/trpc/trpc",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRPC_AVAILABLE,
        "load_error": _TRPC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trpc_available",
            "trpc_memory_add",
            "trpc_memory_search",
        ],
    }


__all__ = [
    "is_trpc_available",
    "trpc_memory_add",
    "trpc_memory_search",
    "trpc_get_info",
]

if _TRPC_AVAILABLE:
    _logger.info("tRPC adapter configured")
else:
    _logger.debug("tRPC adapter not configured")
