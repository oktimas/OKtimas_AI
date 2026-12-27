"""kg-memory integration for OKTIMAS.

kg-memory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mironmax/kg-memory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KG_MEMORY_URL',)
_KG_MEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KG_MEMORY_ENDPOINT = _val
        break
_KG_MEMORY_AVAILABLE = bool(_KG_MEMORY_ENDPOINT)
_KG_MEMORY_IMPORT_ERROR = None if _KG_MEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kg-memory adapter"
)


_logger = logging.getLogger("oktimas.kg_memory")


def is_kg_memory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KG_MEMORY_AVAILABLE


def kg_memory_memory_add(text: str, namespace: str = "kg_memory") -> str:
    """Store a note in the OKTIMAS memory layer under the kg-memory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kg_memory_memory_search(query: str, namespace: str = "kg_memory", k: int = 3) -> list:
    """Search OKTIMAS memory for kg-memory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kg_memory_get_info() -> dict:
    """Return kg-memory integration info for discovery/registry."""
    return {
        "name": "kg-memory",
        "repo": "https://github.com/mironmax/kg-memory",
        "license": "unverified",
        "kind": "adapter",
        "available": _KG_MEMORY_AVAILABLE,
        "load_error": _KG_MEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kg_memory_available",
            "kg_memory_memory_add",
            "kg_memory_memory_search",
        ],
    }


__all__ = [
    "is_kg_memory_available",
    "kg_memory_memory_add",
    "kg_memory_memory_search",
    "kg_memory_get_info",
]

if _KG_MEMORY_AVAILABLE:
    _logger.info("kg-memory adapter configured")
else:
    _logger.debug("kg-memory adapter not configured")
