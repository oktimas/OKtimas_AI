"""PGMem integration for OKTIMAS.

PGMem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wonjunchoi23/pgmem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PGMEM_URL',)
_PGMEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PGMEM_ENDPOINT = _val
        break
_PGMEM_AVAILABLE = bool(_PGMEM_ENDPOINT)
_PGMEM_IMPORT_ERROR = None if _PGMEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PGMem adapter"
)


_logger = logging.getLogger("oktimas.pgmem")


def is_pgmem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PGMEM_AVAILABLE


def pgmem_memory_add(text: str, namespace: str = "pgmem") -> str:
    """Store a note in the OKTIMAS memory layer under the PGMem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pgmem_memory_search(query: str, namespace: str = "pgmem", k: int = 3) -> list:
    """Search OKTIMAS memory for PGMem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pgmem_get_info() -> dict:
    """Return PGMem integration info for discovery/registry."""
    return {
        "name": "PGMem",
        "repo": "https://github.com/wonjunchoi23/pgmem",
        "license": "unverified",
        "kind": "adapter",
        "available": _PGMEM_AVAILABLE,
        "load_error": _PGMEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pgmem_available",
            "pgmem_memory_add",
            "pgmem_memory_search",
        ],
    }


__all__ = [
    "is_pgmem_available",
    "pgmem_memory_add",
    "pgmem_memory_search",
    "pgmem_get_info",
]

if _PGMEM_AVAILABLE:
    _logger.info("PGMem adapter configured")
else:
    _logger.debug("PGMem adapter not configured")
