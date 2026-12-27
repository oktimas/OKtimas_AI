"""SynLogic integration for OKTIMAS.

SynLogic (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/minimax-ai/synlogic

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SYNLOGIC_URL',)
_SYNLOGIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SYNLOGIC_ENDPOINT = _val
        break
_SYNLOGIC_AVAILABLE = bool(_SYNLOGIC_ENDPOINT)
_SYNLOGIC_IMPORT_ERROR = None if _SYNLOGIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SynLogic adapter"
)


_logger = logging.getLogger("oktimas.synlogic")


def is_synlogic_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SYNLOGIC_AVAILABLE


def synlogic_memory_add(text: str, namespace: str = "synlogic") -> str:
    """Store a note in the OKTIMAS memory layer under the SynLogic namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def synlogic_memory_search(query: str, namespace: str = "synlogic", k: int = 3) -> list:
    """Search OKTIMAS memory for SynLogic notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def synlogic_get_info() -> dict:
    """Return SynLogic integration info for discovery/registry."""
    return {
        "name": "SynLogic",
        "repo": "https://github.com/minimax-ai/synlogic",
        "license": "unverified",
        "kind": "adapter",
        "available": _SYNLOGIC_AVAILABLE,
        "load_error": _SYNLOGIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_synlogic_available",
            "synlogic_memory_add",
            "synlogic_memory_search",
        ],
    }


__all__ = [
    "is_synlogic_available",
    "synlogic_memory_add",
    "synlogic_memory_search",
    "synlogic_get_info",
]

if _SYNLOGIC_AVAILABLE:
    _logger.info("SynLogic adapter configured")
else:
    _logger.debug("SynLogic adapter not configured")
