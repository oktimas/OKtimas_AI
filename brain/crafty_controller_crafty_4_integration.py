"""crafty-controller/crafty-4 integration for OKTIMAS.

crafty-controller/crafty-4 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/crafty-controller/crafty-4

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CRAFTY_CONTROLLER_CRAFTY_4_URL',)
_CRAFTY_CONTROLLER_CRAFTY_4_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CRAFTY_CONTROLLER_CRAFTY_4_ENDPOINT = _val
        break
_CRAFTY_CONTROLLER_CRAFTY_4_AVAILABLE = bool(_CRAFTY_CONTROLLER_CRAFTY_4_ENDPOINT)
_CRAFTY_CONTROLLER_CRAFTY_4_IMPORT_ERROR = None if _CRAFTY_CONTROLLER_CRAFTY_4_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the crafty-controller/crafty-4 adapter"
)


_logger = logging.getLogger("oktimas.crafty_controller_crafty_4")


def is_crafty_controller_crafty_4_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CRAFTY_CONTROLLER_CRAFTY_4_AVAILABLE


def crafty_controller_crafty_4_memory_add(text: str, namespace: str = "crafty_controller_crafty_4") -> str:
    """Store a note in the OKTIMAS memory layer under the crafty-controller/crafty-4 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def crafty_controller_crafty_4_memory_search(query: str, namespace: str = "crafty_controller_crafty_4", k: int = 3) -> list:
    """Search OKTIMAS memory for crafty-controller/crafty-4 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def crafty_controller_crafty_4_get_info() -> dict:
    """Return crafty-controller/crafty-4 integration info for discovery/registry."""
    return {
        "name": "crafty-controller/crafty-4",
        "repo": "https://github.com/crafty-controller/crafty-4",
        "license": "unverified",
        "kind": "adapter",
        "available": _CRAFTY_CONTROLLER_CRAFTY_4_AVAILABLE,
        "load_error": _CRAFTY_CONTROLLER_CRAFTY_4_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_crafty_controller_crafty_4_available",
            "crafty_controller_crafty_4_memory_add",
            "crafty_controller_crafty_4_memory_search",
        ],
    }


__all__ = [
    "is_crafty_controller_crafty_4_available",
    "crafty_controller_crafty_4_memory_add",
    "crafty_controller_crafty_4_memory_search",
    "crafty_controller_crafty_4_get_info",
]

if _CRAFTY_CONTROLLER_CRAFTY_4_AVAILABLE:
    _logger.info("crafty-controller/crafty-4 adapter configured")
else:
    _logger.debug("crafty-controller/crafty-4 adapter not configured")
