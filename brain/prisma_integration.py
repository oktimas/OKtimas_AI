"""Prisma integration for OKTIMAS.

Prisma (Apache-2.0) [331] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/prisma/prisma

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PRISMA_GATEWAY_URL',)
_PRISMA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PRISMA_ENDPOINT = _val
        break
_PRISMA_AVAILABLE = bool(_PRISMA_ENDPOINT)
_PRISMA_IMPORT_ERROR = None if _PRISMA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Prisma adapter"
)


_logger = logging.getLogger("oktimas.prisma")


def is_prisma_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PRISMA_AVAILABLE


def prisma_memory_add(text: str, namespace: str = "prisma") -> str:
    """Store a note in the OKTIMAS memory layer under the Prisma namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prisma_memory_search(query: str, namespace: str = "prisma", k: int = 3) -> list:
    """Search OKTIMAS memory for Prisma notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def prisma_get_info() -> dict:
    """Return Prisma integration info for discovery/registry."""
    return {
        "name": "Prisma",
        "repo": "https://github.com/prisma/prisma",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _PRISMA_AVAILABLE,
        "load_error": _PRISMA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_prisma_available",
            "prisma_memory_add",
            "prisma_memory_search",
        ],
    }


__all__ = [
    "is_prisma_available",
    "prisma_memory_add",
    "prisma_memory_search",
    "prisma_get_info",
]

if _PRISMA_AVAILABLE:
    _logger.info("Prisma adapter configured")
else:
    _logger.debug("Prisma adapter not configured")
