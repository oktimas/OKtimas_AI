"""Vue integration for OKTIMAS.

Vue (unverified) [491] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vuejs/core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CORE_ENDPOINT = _val
        break
_CORE_AVAILABLE = bool(_CORE_ENDPOINT)
_CORE_IMPORT_ERROR = None if _CORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vue adapter"
)


_logger = logging.getLogger("oktimas.core")


def is_core_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CORE_AVAILABLE


def core_memory_add(text: str, namespace: str = "core") -> str:
    """Store a note in the OKTIMAS memory layer under the Vue namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def core_memory_search(query: str, namespace: str = "core", k: int = 3) -> list:
    """Search OKTIMAS memory for Vue notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def core_get_info() -> dict:
    """Return Vue integration info for discovery/registry."""
    return {
        "name": "Vue",
        "repo": "https://github.com/vuejs/core",
        "license": "unverified",
        "kind": "adapter",
        "available": _CORE_AVAILABLE,
        "load_error": _CORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_core_available",
            "core_memory_add",
            "core_memory_search",
        ],
    }


__all__ = [
    "is_core_available",
    "core_memory_add",
    "core_memory_search",
    "core_get_info",
]

if _CORE_AVAILABLE:
    _logger.info("Vue adapter configured")
else:
    _logger.debug("Vue adapter not configured")
