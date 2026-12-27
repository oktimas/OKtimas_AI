"""Aphrodite Engine integration for OKTIMAS.

Aphrodite Engine (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aphrodite-engine/aphrodite-engine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APHRODITE_ENGINE_URL',)
_APHRODITE_ENGINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APHRODITE_ENGINE_ENDPOINT = _val
        break
_APHRODITE_ENGINE_AVAILABLE = bool(_APHRODITE_ENGINE_ENDPOINT)
_APHRODITE_ENGINE_IMPORT_ERROR = None if _APHRODITE_ENGINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Aphrodite Engine adapter"
)


_logger = logging.getLogger("oktimas.aphrodite_engine")


def is_aphrodite_engine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APHRODITE_ENGINE_AVAILABLE


def aphrodite_engine_memory_add(text: str, namespace: str = "aphrodite_engine") -> str:
    """Store a note in the OKTIMAS memory layer under the Aphrodite Engine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aphrodite_engine_memory_search(query: str, namespace: str = "aphrodite_engine", k: int = 3) -> list:
    """Search OKTIMAS memory for Aphrodite Engine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aphrodite_engine_get_info() -> dict:
    """Return Aphrodite Engine integration info for discovery/registry."""
    return {
        "name": "Aphrodite Engine",
        "repo": "https://github.com/aphrodite-engine/aphrodite-engine",
        "license": "unverified",
        "kind": "adapter",
        "available": _APHRODITE_ENGINE_AVAILABLE,
        "load_error": _APHRODITE_ENGINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aphrodite_engine_available",
            "aphrodite_engine_memory_add",
            "aphrodite_engine_memory_search",
        ],
    }


__all__ = [
    "is_aphrodite_engine_available",
    "aphrodite_engine_memory_add",
    "aphrodite_engine_memory_search",
    "aphrodite_engine_get_info",
]

if _APHRODITE_ENGINE_AVAILABLE:
    _logger.info("Aphrodite Engine adapter configured")
else:
    _logger.debug("Aphrodite Engine adapter not configured")
