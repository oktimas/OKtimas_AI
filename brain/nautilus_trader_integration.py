"""NautilusTrader integration for OKTIMAS.

NautilusTrader (LGPL-3.0-or-later) [592] — optional Python package bridge with OKTIMAS memory.
https://github.com/nautechsystems/nautilus_trader

License: LGPL-3.0-or-later. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NAUTILUS_TRADER_AVAILABLE = False
_NAUTILUS_TRADER_IMPORT_ERROR = None
try:
    import nautilus_trader  # type: ignore
    _NAUTILUS_TRADER_AVAILABLE = True
    _NAUTILUS_TRADER_IMPORT_ERROR = None
except BaseException as exc:
    _NAUTILUS_TRADER_AVAILABLE = False
    _NAUTILUS_TRADER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.nautilus_trader")
_ENV_REQUIRED = ()


def is_nautilus_trader_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NAUTILUS_TRADER_AVAILABLE


def nautilus_trader_memory_add(text: str, namespace: str = "nautilus_trader") -> str:
    """Store a note in the OKTIMAS memory layer under the NautilusTrader namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nautilus_trader_memory_search(query: str, namespace: str = "nautilus_trader", k: int = 3) -> list:
    """Search OKTIMAS memory for NautilusTrader notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nautilus_trader_get_info() -> dict:
    """Return NautilusTrader integration info for discovery/registry."""
    info = {
        "name": "NautilusTrader",
        "repo": "https://github.com/nautechsystems/nautilus_trader",
        "license": "LGPL-3.0-or-later",
        "package": "nautilus_trader",
        "available": _NAUTILUS_TRADER_AVAILABLE,
        "load_error": _NAUTILUS_TRADER_IMPORT_ERROR,
        "capabilities": [
            "is_nautilus_trader_available",
            "nautilus_trader_memory_add",
            "nautilus_trader_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_nautilus_trader_available",
    "nautilus_trader_memory_add",
    "nautilus_trader_memory_search",
    "nautilus_trader_get_info",
]

if _NAUTILUS_TRADER_AVAILABLE:
    _logger.info("NautilusTrader integration loaded")
else:
    _logger.debug("NautilusTrader not available - no-op bridge")
