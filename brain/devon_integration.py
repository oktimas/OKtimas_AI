"""Devon integration for OKTIMAS.

Devon (AGPL-3.0) [27] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/entropy-research/Devon

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEVON_URL',)
_DEVON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEVON_ENDPOINT = _val
        break
_DEVON_AVAILABLE = bool(_DEVON_ENDPOINT)
_DEVON_IMPORT_ERROR = None if _DEVON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Devon adapter"
)


_logger = logging.getLogger("oktimas.devon")


def is_devon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEVON_AVAILABLE


def devon_memory_add(text: str, namespace: str = "devon") -> str:
    """Store a note in the OKTIMAS memory layer under the Devon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def devon_memory_search(query: str, namespace: str = "devon", k: int = 3) -> list:
    """Search OKTIMAS memory for Devon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def devon_get_info() -> dict:
    """Return Devon integration info for discovery/registry."""
    return {
        "name": "Devon",
        "repo": "https://github.com/entropy-research/Devon",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _DEVON_AVAILABLE,
        "load_error": _DEVON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_devon_available",
            "devon_memory_add",
            "devon_memory_search",
        ],
    }


__all__ = [
    "is_devon_available",
    "devon_memory_add",
    "devon_memory_search",
    "devon_get_info",
]

if _DEVON_AVAILABLE:
    _logger.info("Devon adapter configured")
else:
    _logger.debug("Devon adapter not configured")
