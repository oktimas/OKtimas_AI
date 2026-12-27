"""superpowers integration for OKTIMAS.

superpowers (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/obra/superpowers

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OBRA_SUPERPOWERS_URL',)
_OBRA_SUPERPOWERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OBRA_SUPERPOWERS_ENDPOINT = _val
        break
_OBRA_SUPERPOWERS_AVAILABLE = bool(_OBRA_SUPERPOWERS_ENDPOINT)
_OBRA_SUPERPOWERS_IMPORT_ERROR = None if _OBRA_SUPERPOWERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the superpowers adapter"
)


_logger = logging.getLogger("oktimas.obra_superpowers")


def is_obra_superpowers_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OBRA_SUPERPOWERS_AVAILABLE


def obra_superpowers_memory_add(text: str, namespace: str = "obra_superpowers") -> str:
    """Store a note in the OKTIMAS memory layer under the superpowers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def obra_superpowers_memory_search(query: str, namespace: str = "obra_superpowers", k: int = 3) -> list:
    """Search OKTIMAS memory for superpowers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def obra_superpowers_get_info() -> dict:
    """Return superpowers integration info for discovery/registry."""
    return {
        "name": "superpowers",
        "repo": "https://github.com/obra/superpowers",
        "license": "MIT",
        "kind": "adapter",
        "available": _OBRA_SUPERPOWERS_AVAILABLE,
        "load_error": _OBRA_SUPERPOWERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_obra_superpowers_available",
            "obra_superpowers_memory_add",
            "obra_superpowers_memory_search",
        ],
    }


__all__ = [
    "is_obra_superpowers_available",
    "obra_superpowers_memory_add",
    "obra_superpowers_memory_search",
    "obra_superpowers_get_info",
]

if _OBRA_SUPERPOWERS_AVAILABLE:
    _logger.info("superpowers adapter configured")
else:
    _logger.debug("superpowers adapter not configured")
