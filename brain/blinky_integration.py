"""blinky integration for OKTIMAS.

blinky (MIT) [72] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/seahyinghang8/blinky

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BLINKY_URL',)
_BLINKY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLINKY_ENDPOINT = _val
        break
_BLINKY_AVAILABLE = bool(_BLINKY_ENDPOINT)
_BLINKY_IMPORT_ERROR = None if _BLINKY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the blinky adapter"
)


_logger = logging.getLogger("oktimas.blinky")


def is_blinky_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLINKY_AVAILABLE


def blinky_memory_add(text: str, namespace: str = "blinky") -> str:
    """Store a note in the OKTIMAS memory layer under the blinky namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def blinky_memory_search(query: str, namespace: str = "blinky", k: int = 3) -> list:
    """Search OKTIMAS memory for blinky notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def blinky_get_info() -> dict:
    """Return blinky integration info for discovery/registry."""
    return {
        "name": "blinky",
        "repo": "https://github.com/seahyinghang8/blinky",
        "license": "MIT",
        "kind": "adapter",
        "available": _BLINKY_AVAILABLE,
        "load_error": _BLINKY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_blinky_available",
            "blinky_memory_add",
            "blinky_memory_search",
        ],
    }


__all__ = [
    "is_blinky_available",
    "blinky_memory_add",
    "blinky_memory_search",
    "blinky_get_info",
]

if _BLINKY_AVAILABLE:
    _logger.info("blinky adapter configured")
else:
    _logger.debug("blinky adapter not configured")
