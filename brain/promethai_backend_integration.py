"""PromethAI Backend integration for OKTIMAS.

PromethAI Backend (MIT) [82] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/topoteretes/PromethAI-Backend

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROMETHAI_BACKEND_URL',)
_PROMETHAI_BACKEND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROMETHAI_BACKEND_ENDPOINT = _val
        break
_PROMETHAI_BACKEND_AVAILABLE = bool(_PROMETHAI_BACKEND_ENDPOINT)
_PROMETHAI_BACKEND_IMPORT_ERROR = None if _PROMETHAI_BACKEND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PromethAI Backend adapter"
)


_logger = logging.getLogger("oktimas.promethai_backend")


def is_promethai_backend_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROMETHAI_BACKEND_AVAILABLE


def promethai_backend_memory_add(text: str, namespace: str = "promethai_backend") -> str:
    """Store a note in the OKTIMAS memory layer under the PromethAI Backend namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def promethai_backend_memory_search(query: str, namespace: str = "promethai_backend", k: int = 3) -> list:
    """Search OKTIMAS memory for PromethAI Backend notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def promethai_backend_get_info() -> dict:
    """Return PromethAI Backend integration info for discovery/registry."""
    return {
        "name": "PromethAI Backend",
        "repo": "https://github.com/topoteretes/PromethAI-Backend",
        "license": "MIT",
        "kind": "adapter",
        "available": _PROMETHAI_BACKEND_AVAILABLE,
        "load_error": _PROMETHAI_BACKEND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_promethai_backend_available",
            "promethai_backend_memory_add",
            "promethai_backend_memory_search",
        ],
    }


__all__ = [
    "is_promethai_backend_available",
    "promethai_backend_memory_add",
    "promethai_backend_memory_search",
    "promethai_backend_get_info",
]

if _PROMETHAI_BACKEND_AVAILABLE:
    _logger.info("PromethAI Backend adapter configured")
else:
    _logger.debug("PromethAI Backend adapter not configured")
