"""AutoRAG integration for OKTIMAS.

AutoRAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/marker-inc-korea/autorag

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTORAG_URL',)
_AUTORAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTORAG_ENDPOINT = _val
        break
_AUTORAG_AVAILABLE = bool(_AUTORAG_ENDPOINT)
_AUTORAG_IMPORT_ERROR = None if _AUTORAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoRAG adapter"
)


_logger = logging.getLogger("oktimas.autorag")


def is_autorag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTORAG_AVAILABLE


def autorag_memory_add(text: str, namespace: str = "autorag") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoRAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autorag_memory_search(query: str, namespace: str = "autorag", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoRAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autorag_get_info() -> dict:
    """Return AutoRAG integration info for discovery/registry."""
    return {
        "name": "AutoRAG",
        "repo": "https://github.com/marker-inc-korea/autorag",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTORAG_AVAILABLE,
        "load_error": _AUTORAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autorag_available",
            "autorag_memory_add",
            "autorag_memory_search",
        ],
    }


__all__ = [
    "is_autorag_available",
    "autorag_memory_add",
    "autorag_memory_search",
    "autorag_get_info",
]

if _AUTORAG_AVAILABLE:
    _logger.info("AutoRAG adapter configured")
else:
    _logger.debug("AutoRAG adapter not configured")
