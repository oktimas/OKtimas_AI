"""core integration for OKTIMAS.

core (GPL-3.0) [108] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cheshire-cat-ai/core

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CORE_J_URL',)
_CORE_J_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CORE_J_ENDPOINT = _val
        break
_CORE_J_AVAILABLE = bool(_CORE_J_ENDPOINT)
_CORE_J_IMPORT_ERROR = None if _CORE_J_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the core adapter"
)


_logger = logging.getLogger("oktimas.core_j")


def is_core_j_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CORE_J_AVAILABLE


def core_j_memory_add(text: str, namespace: str = "core_j") -> str:
    """Store a note in the OKTIMAS memory layer under the core namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def core_j_memory_search(query: str, namespace: str = "core_j", k: int = 3) -> list:
    """Search OKTIMAS memory for core notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def core_j_get_info() -> dict:
    """Return core integration info for discovery/registry."""
    return {
        "name": "core",
        "repo": "https://github.com/cheshire-cat-ai/core",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _CORE_J_AVAILABLE,
        "load_error": _CORE_J_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_core_j_available",
            "core_j_memory_add",
            "core_j_memory_search",
        ],
    }


__all__ = [
    "is_core_j_available",
    "core_j_memory_add",
    "core_j_memory_search",
    "core_j_get_info",
]

if _CORE_J_AVAILABLE:
    _logger.info("core adapter configured")
else:
    _logger.debug("core adapter not configured")
