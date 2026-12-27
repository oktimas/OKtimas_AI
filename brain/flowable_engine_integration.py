"""Flowable integration for OKTIMAS.

Flowable (unverified) [560] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/flowable/flowable-engine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FLOWABLE_ENGINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLOWABLE_ENGINE_ENDPOINT = _val
        break
_FLOWABLE_ENGINE_AVAILABLE = bool(_FLOWABLE_ENGINE_ENDPOINT)
_FLOWABLE_ENGINE_IMPORT_ERROR = None if _FLOWABLE_ENGINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Flowable adapter"
)


_logger = logging.getLogger("oktimas.flowable_engine")


def is_flowable_engine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLOWABLE_ENGINE_AVAILABLE


def flowable_engine_memory_add(text: str, namespace: str = "flowable_engine") -> str:
    """Store a note in the OKTIMAS memory layer under the Flowable namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flowable_engine_memory_search(query: str, namespace: str = "flowable_engine", k: int = 3) -> list:
    """Search OKTIMAS memory for Flowable notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flowable_engine_get_info() -> dict:
    """Return Flowable integration info for discovery/registry."""
    return {
        "name": "Flowable",
        "repo": "https://github.com/flowable/flowable-engine",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLOWABLE_ENGINE_AVAILABLE,
        "load_error": _FLOWABLE_ENGINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_flowable_engine_available",
            "flowable_engine_memory_add",
            "flowable_engine_memory_search",
        ],
    }


__all__ = [
    "is_flowable_engine_available",
    "flowable_engine_memory_add",
    "flowable_engine_memory_search",
    "flowable_engine_get_info",
]

if _FLOWABLE_ENGINE_AVAILABLE:
    _logger.info("Flowable adapter configured")
else:
    _logger.debug("Flowable adapter not configured")
