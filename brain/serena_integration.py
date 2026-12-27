"""Serena integration for OKTIMAS.

Serena (MIT) [B142] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/oraios/serena

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SERENA_DIR',)
_SERENA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SERENA_ENDPOINT = _val
        break
_SERENA_AVAILABLE = bool(_SERENA_ENDPOINT)
_SERENA_IMPORT_ERROR = None if _SERENA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Serena adapter"
)


_logger = logging.getLogger("oktimas.serena")


def is_serena_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SERENA_AVAILABLE


def serena_memory_add(text: str, namespace: str = "serena") -> str:
    """Store a note in the OKTIMAS memory layer under the Serena namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def serena_memory_search(query: str, namespace: str = "serena", k: int = 3) -> list:
    """Search OKTIMAS memory for Serena notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def serena_get_info() -> dict:
    """Return Serena integration info for discovery/registry."""
    return {
        "name": "Serena",
        "repo": "https://github.com/oraios/serena",
        "license": "MIT",
        "kind": "adapter",
        "available": _SERENA_AVAILABLE,
        "load_error": _SERENA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_serena_available",
            "serena_memory_add",
            "serena_memory_search",
        ],
    }


__all__ = [
    "is_serena_available",
    "serena_memory_add",
    "serena_memory_search",
    "serena_get_info",
]

if _SERENA_AVAILABLE:
    _logger.info("Serena adapter configured")
else:
    _logger.debug("Serena adapter not configured")
