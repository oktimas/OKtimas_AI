"""That Open Engine integration for OKTIMAS.

Web BIM components (JS).
https://github.com/ThatOpen/engine_components

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THATOPEN_GATEWAY_URL',)
_THATOPEN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THATOPEN_ENDPOINT = _val
        break
_THATOPEN_AVAILABLE = bool(_THATOPEN_ENDPOINT)
_THATOPEN_IMPORT_ERROR = None if _THATOPEN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the That Open Engine adapter"
)


_logger = logging.getLogger("oktimas.thatopen")


def is_thatopen_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THATOPEN_AVAILABLE


def thatopen_memory_add(text: str, namespace: str = "thatopen") -> str:
    """Store a note in the OKTIMAS memory layer under the That Open Engine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def thatopen_memory_search(query: str, namespace: str = "thatopen", k: int = 3) -> list:
    """Search OKTIMAS memory for That Open Engine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def thatopen_get_info() -> dict:
    """Return That Open Engine integration info for discovery/registry."""
    return {
        "name": "That Open Engine",
        "repo": "https://github.com/ThatOpen/engine_components",
        "license": "MIT",
        "kind": "adapter",
        "available": _THATOPEN_AVAILABLE,
        "load_error": _THATOPEN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_thatopen_available",
            "thatopen_memory_add",
            "thatopen_memory_search",
        ],
    }


__all__ = [
    "is_thatopen_available",
    "thatopen_memory_add",
    "thatopen_memory_search",
    "thatopen_get_info",
]

if _THATOPEN_AVAILABLE:
    _logger.info("That Open Engine adapter configured")
else:
    _logger.debug("That Open Engine adapter not configured")
