"""Fastify integration for OKTIMAS.

Fastify (unverified) [507] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fastify/fastify

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FASTIFY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FASTIFY_ENDPOINT = _val
        break
_FASTIFY_AVAILABLE = bool(_FASTIFY_ENDPOINT)
_FASTIFY_IMPORT_ERROR = None if _FASTIFY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Fastify adapter"
)


_logger = logging.getLogger("oktimas.fastify")


def is_fastify_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FASTIFY_AVAILABLE


def fastify_memory_add(text: str, namespace: str = "fastify") -> str:
    """Store a note in the OKTIMAS memory layer under the Fastify namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fastify_memory_search(query: str, namespace: str = "fastify", k: int = 3) -> list:
    """Search OKTIMAS memory for Fastify notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fastify_get_info() -> dict:
    """Return Fastify integration info for discovery/registry."""
    return {
        "name": "Fastify",
        "repo": "https://github.com/fastify/fastify",
        "license": "unverified",
        "kind": "adapter",
        "available": _FASTIFY_AVAILABLE,
        "load_error": _FASTIFY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fastify_available",
            "fastify_memory_add",
            "fastify_memory_search",
        ],
    }


__all__ = [
    "is_fastify_available",
    "fastify_memory_add",
    "fastify_memory_search",
    "fastify_get_info",
]

if _FASTIFY_AVAILABLE:
    _logger.info("Fastify adapter configured")
else:
    _logger.debug("Fastify adapter not configured")
