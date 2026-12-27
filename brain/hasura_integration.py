"""Hasura integration for OKTIMAS.

Hasura (Apache-2.0) [B300] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hasura/graphql-engine

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HASURA_URL',)
_HASURA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HASURA_ENDPOINT = _val
        break
_HASURA_AVAILABLE = bool(_HASURA_ENDPOINT)
_HASURA_IMPORT_ERROR = None if _HASURA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hasura adapter"
)


_logger = logging.getLogger("oktimas.hasura")


def is_hasura_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HASURA_AVAILABLE


def hasura_memory_add(text: str, namespace: str = "hasura") -> str:
    """Store a note in the OKTIMAS memory layer under the Hasura namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hasura_memory_search(query: str, namespace: str = "hasura", k: int = 3) -> list:
    """Search OKTIMAS memory for Hasura notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hasura_get_info() -> dict:
    """Return Hasura integration info for discovery/registry."""
    return {
        "name": "Hasura",
        "repo": "https://github.com/hasura/graphql-engine",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _HASURA_AVAILABLE,
        "load_error": _HASURA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hasura_available",
            "hasura_memory_add",
            "hasura_memory_search",
        ],
    }


__all__ = [
    "is_hasura_available",
    "hasura_memory_add",
    "hasura_memory_search",
    "hasura_get_info",
]

if _HASURA_AVAILABLE:
    _logger.info("Hasura adapter configured")
else:
    _logger.debug("Hasura adapter not configured")
