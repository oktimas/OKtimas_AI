"""westworld integration for OKTIMAS.

westworld (MIT) [80] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TheoLvs/westworld

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WESTWORLD_URL',)
_WESTWORLD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WESTWORLD_ENDPOINT = _val
        break
_WESTWORLD_AVAILABLE = bool(_WESTWORLD_ENDPOINT)
_WESTWORLD_IMPORT_ERROR = None if _WESTWORLD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the westworld adapter"
)


_logger = logging.getLogger("oktimas.westworld")


def is_westworld_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WESTWORLD_AVAILABLE


def westworld_memory_add(text: str, namespace: str = "westworld") -> str:
    """Store a note in the OKTIMAS memory layer under the westworld namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def westworld_memory_search(query: str, namespace: str = "westworld", k: int = 3) -> list:
    """Search OKTIMAS memory for westworld notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def westworld_get_info() -> dict:
    """Return westworld integration info for discovery/registry."""
    return {
        "name": "westworld",
        "repo": "https://github.com/TheoLvs/westworld",
        "license": "MIT",
        "kind": "adapter",
        "available": _WESTWORLD_AVAILABLE,
        "load_error": _WESTWORLD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_westworld_available",
            "westworld_memory_add",
            "westworld_memory_search",
        ],
    }


__all__ = [
    "is_westworld_available",
    "westworld_memory_add",
    "westworld_memory_search",
    "westworld_get_info",
]

if _WESTWORLD_AVAILABLE:
    _logger.info("westworld adapter configured")
else:
    _logger.debug("westworld adapter not configured")
