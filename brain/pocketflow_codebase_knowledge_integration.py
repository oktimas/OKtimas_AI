"""PocketFlow Codebase Knowledge integration for OKTIMAS.

PocketFlow Codebase Knowledge (unverified) [336] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/The-Pocket/PocketFlow-Tutorial-Codebase-Knowledge

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('POCKETFLOW_CODEBASE_KNOWLEDGE_URL',)
_POCKETFLOW_CODEBASE_KNOWLEDGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POCKETFLOW_CODEBASE_KNOWLEDGE_ENDPOINT = _val
        break
_POCKETFLOW_CODEBASE_KNOWLEDGE_AVAILABLE = bool(_POCKETFLOW_CODEBASE_KNOWLEDGE_ENDPOINT)
_POCKETFLOW_CODEBASE_KNOWLEDGE_IMPORT_ERROR = None if _POCKETFLOW_CODEBASE_KNOWLEDGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PocketFlow Codebase Knowledge adapter"
)


_logger = logging.getLogger("oktimas.pocketflow_codebase_knowledge")


def is_pocketflow_codebase_knowledge_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POCKETFLOW_CODEBASE_KNOWLEDGE_AVAILABLE


def pocketflow_codebase_knowledge_memory_add(text: str, namespace: str = "pocketflow_codebase_knowledge") -> str:
    """Store a note in the OKTIMAS memory layer under the PocketFlow Codebase Knowledge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pocketflow_codebase_knowledge_memory_search(query: str, namespace: str = "pocketflow_codebase_knowledge", k: int = 3) -> list:
    """Search OKTIMAS memory for PocketFlow Codebase Knowledge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pocketflow_codebase_knowledge_get_info() -> dict:
    """Return PocketFlow Codebase Knowledge integration info for discovery/registry."""
    return {
        "name": "PocketFlow Codebase Knowledge",
        "repo": "https://github.com/The-Pocket/PocketFlow-Tutorial-Codebase-Knowledge",
        "license": "unverified",
        "kind": "adapter",
        "available": _POCKETFLOW_CODEBASE_KNOWLEDGE_AVAILABLE,
        "load_error": _POCKETFLOW_CODEBASE_KNOWLEDGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pocketflow_codebase_knowledge_available",
            "pocketflow_codebase_knowledge_memory_add",
            "pocketflow_codebase_knowledge_memory_search",
        ],
    }


__all__ = [
    "is_pocketflow_codebase_knowledge_available",
    "pocketflow_codebase_knowledge_memory_add",
    "pocketflow_codebase_knowledge_memory_search",
    "pocketflow_codebase_knowledge_get_info",
]

if _POCKETFLOW_CODEBASE_KNOWLEDGE_AVAILABLE:
    _logger.info("PocketFlow Codebase Knowledge adapter configured")
else:
    _logger.debug("PocketFlow Codebase Knowledge adapter not configured")
