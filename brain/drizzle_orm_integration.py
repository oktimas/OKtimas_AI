"""Drizzle ORM integration for OKTIMAS.

Drizzle ORM (unverified) [503] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/drizzle-team/drizzle-orm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DRIZZLE_ORM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DRIZZLE_ORM_ENDPOINT = _val
        break
_DRIZZLE_ORM_AVAILABLE = bool(_DRIZZLE_ORM_ENDPOINT)
_DRIZZLE_ORM_IMPORT_ERROR = None if _DRIZZLE_ORM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Drizzle ORM adapter"
)


_logger = logging.getLogger("oktimas.drizzle_orm")


def is_drizzle_orm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DRIZZLE_ORM_AVAILABLE


def drizzle_orm_memory_add(text: str, namespace: str = "drizzle_orm") -> str:
    """Store a note in the OKTIMAS memory layer under the Drizzle ORM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def drizzle_orm_memory_search(query: str, namespace: str = "drizzle_orm", k: int = 3) -> list:
    """Search OKTIMAS memory for Drizzle ORM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def drizzle_orm_get_info() -> dict:
    """Return Drizzle ORM integration info for discovery/registry."""
    return {
        "name": "Drizzle ORM",
        "repo": "https://github.com/drizzle-team/drizzle-orm",
        "license": "unverified",
        "kind": "adapter",
        "available": _DRIZZLE_ORM_AVAILABLE,
        "load_error": _DRIZZLE_ORM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_drizzle_orm_available",
            "drizzle_orm_memory_add",
            "drizzle_orm_memory_search",
        ],
    }


__all__ = [
    "is_drizzle_orm_available",
    "drizzle_orm_memory_add",
    "drizzle_orm_memory_search",
    "drizzle_orm_get_info",
]

if _DRIZZLE_ORM_AVAILABLE:
    _logger.info("Drizzle ORM adapter configured")
else:
    _logger.debug("Drizzle ORM adapter not configured")
