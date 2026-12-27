"""Open Source Risk Engine integration for OKTIMAS.

Open Source Risk Engine (unverified) [608] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenSourceRisk/Engine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ENGINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ENGINE_ENDPOINT = _val
        break
_ENGINE_AVAILABLE = bool(_ENGINE_ENDPOINT)
_ENGINE_IMPORT_ERROR = None if _ENGINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open Source Risk Engine adapter"
)


_logger = logging.getLogger("oktimas.engine")


def is_engine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ENGINE_AVAILABLE


def engine_memory_add(text: str, namespace: str = "engine") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Source Risk Engine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def engine_memory_search(query: str, namespace: str = "engine", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Source Risk Engine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def engine_get_info() -> dict:
    """Return Open Source Risk Engine integration info for discovery/registry."""
    return {
        "name": "Open Source Risk Engine",
        "repo": "https://github.com/OpenSourceRisk/Engine",
        "license": "unverified",
        "kind": "adapter",
        "available": _ENGINE_AVAILABLE,
        "load_error": _ENGINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_engine_available",
            "engine_memory_add",
            "engine_memory_search",
        ],
    }


__all__ = [
    "is_engine_available",
    "engine_memory_add",
    "engine_memory_search",
    "engine_get_info",
]

if _ENGINE_AVAILABLE:
    _logger.info("Open Source Risk Engine adapter configured")
else:
    _logger.debug("Open Source Risk Engine adapter not configured")
