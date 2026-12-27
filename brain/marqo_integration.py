"""Marqo integration for OKTIMAS.

Marqo (unverified) [464] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/marqo-ai/marqo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MARQO_URL',)
_MARQO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MARQO_ENDPOINT = _val
        break
_MARQO_AVAILABLE = bool(_MARQO_ENDPOINT)
_MARQO_IMPORT_ERROR = None if _MARQO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Marqo adapter"
)


_logger = logging.getLogger("oktimas.marqo")


def is_marqo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MARQO_AVAILABLE


def marqo_memory_add(text: str, namespace: str = "marqo") -> str:
    """Store a note in the OKTIMAS memory layer under the Marqo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def marqo_memory_search(query: str, namespace: str = "marqo", k: int = 3) -> list:
    """Search OKTIMAS memory for Marqo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def marqo_get_info() -> dict:
    """Return Marqo integration info for discovery/registry."""
    return {
        "name": "Marqo",
        "repo": "https://github.com/marqo-ai/marqo",
        "license": "unverified",
        "kind": "adapter",
        "available": _MARQO_AVAILABLE,
        "load_error": _MARQO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_marqo_available",
            "marqo_memory_add",
            "marqo_memory_search",
        ],
    }


__all__ = [
    "is_marqo_available",
    "marqo_memory_add",
    "marqo_memory_search",
    "marqo_get_info",
]

if _MARQO_AVAILABLE:
    _logger.info("Marqo adapter configured")
else:
    _logger.debug("Marqo adapter not configured")
