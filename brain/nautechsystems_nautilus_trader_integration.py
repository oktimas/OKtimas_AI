"""nautilus_trader integration for OKTIMAS.

nautilus_trader (license LGPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nautechsystems/nautilus_trader

License: LGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NAUTECHSYSTEMS_NAUTILUS_TRADER_URL',)
_NAUTECHSYSTEMS_NAUTILUS_TRADER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NAUTECHSYSTEMS_NAUTILUS_TRADER_ENDPOINT = _val
        break
_NAUTECHSYSTEMS_NAUTILUS_TRADER_AVAILABLE = bool(_NAUTECHSYSTEMS_NAUTILUS_TRADER_ENDPOINT)
_NAUTECHSYSTEMS_NAUTILUS_TRADER_IMPORT_ERROR = None if _NAUTECHSYSTEMS_NAUTILUS_TRADER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nautilus_trader adapter"
)


_logger = logging.getLogger("oktimas.nautechsystems_nautilus_trader")


def is_nautechsystems_nautilus_trader_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NAUTECHSYSTEMS_NAUTILUS_TRADER_AVAILABLE


def nautechsystems_nautilus_trader_memory_add(text: str, namespace: str = "nautechsystems_nautilus_trader") -> str:
    """Store a note in the OKTIMAS memory layer under the nautilus_trader namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nautechsystems_nautilus_trader_memory_search(query: str, namespace: str = "nautechsystems_nautilus_trader", k: int = 3) -> list:
    """Search OKTIMAS memory for nautilus_trader notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nautechsystems_nautilus_trader_get_info() -> dict:
    """Return nautilus_trader integration info for discovery/registry."""
    return {
        "name": "nautilus_trader",
        "repo": "https://github.com/nautechsystems/nautilus_trader",
        "license": "LGPL-3.0",
        "kind": "adapter",
        "available": _NAUTECHSYSTEMS_NAUTILUS_TRADER_AVAILABLE,
        "load_error": _NAUTECHSYSTEMS_NAUTILUS_TRADER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nautechsystems_nautilus_trader_available",
            "nautechsystems_nautilus_trader_memory_add",
            "nautechsystems_nautilus_trader_memory_search",
        ],
    }


__all__ = [
    "is_nautechsystems_nautilus_trader_available",
    "nautechsystems_nautilus_trader_memory_add",
    "nautechsystems_nautilus_trader_memory_search",
    "nautechsystems_nautilus_trader_get_info",
]

if _NAUTECHSYSTEMS_NAUTILUS_TRADER_AVAILABLE:
    _logger.info("nautilus_trader adapter configured")
else:
    _logger.debug("nautilus_trader adapter not configured")
