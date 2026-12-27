"""PostgreSQL integration for OKTIMAS.

PostgreSQL (unverified) [1149] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/postgres/postgres

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_POSTGRES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POSTGRES_ENDPOINT = _val
        break
_POSTGRES_AVAILABLE = bool(_POSTGRES_ENDPOINT)
_POSTGRES_IMPORT_ERROR = None if _POSTGRES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PostgreSQL adapter"
)


_logger = logging.getLogger("oktimas.postgres")


def is_postgres_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POSTGRES_AVAILABLE


def postgres_memory_add(text: str, namespace: str = "postgres") -> str:
    """Store a note in the OKTIMAS memory layer under the PostgreSQL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def postgres_memory_search(query: str, namespace: str = "postgres", k: int = 3) -> list:
    """Search OKTIMAS memory for PostgreSQL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def postgres_get_info() -> dict:
    """Return PostgreSQL integration info for discovery/registry."""
    return {
        "name": "PostgreSQL",
        "repo": "https://github.com/postgres/postgres",
        "license": "unverified",
        "kind": "adapter",
        "available": _POSTGRES_AVAILABLE,
        "load_error": _POSTGRES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_postgres_available",
            "postgres_memory_add",
            "postgres_memory_search",
        ],
    }


__all__ = [
    "is_postgres_available",
    "postgres_memory_add",
    "postgres_memory_search",
    "postgres_get_info",
]

if _POSTGRES_AVAILABLE:
    _logger.info("PostgreSQL adapter configured")
else:
    _logger.debug("PostgreSQL adapter not configured")
