"""Hummingbot integration for OKTIMAS.

Market-making/arbitrage bot framework; strategy helpers, paper mode only.
https://github.com/hummingbot/hummingbot

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_HUMMINGBOT_AVAILABLE = False
_HUMMINGBOT_IMPORT_ERROR = None
try:
    import hummingbot  # type: ignore
    _HUMMINGBOT_AVAILABLE = True
    _HUMMINGBOT_IMPORT_ERROR = None
except Exception as exc:
    _HUMMINGBOT_AVAILABLE = False
    _HUMMINGBOT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.hummingbot")
_ENV_REQUIRED = ()


def is_hummingbot_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _HUMMINGBOT_AVAILABLE


def hummingbot_memory_add(text: str, namespace: str = "hummingbot") -> str:
    """Store a note in the OKTIMAS memory layer under the Hummingbot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hummingbot_memory_search(query: str, namespace: str = "hummingbot", k: int = 3) -> list:
    """Search OKTIMAS memory for Hummingbot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hummingbot_get_info() -> dict:
    """Return Hummingbot integration info for discovery/registry."""
    info = {
        "name": "Hummingbot",
        "repo": "https://github.com/hummingbot/hummingbot",
        "license": "Apache-2.0",
        "package": "hummingbot",
        "available": _HUMMINGBOT_AVAILABLE,
        "load_error": _HUMMINGBOT_IMPORT_ERROR,
        "capabilities": [
            "is_hummingbot_available",
            "hummingbot_memory_add",
            "hummingbot_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_hummingbot_available",
    "hummingbot_memory_add",
    "hummingbot_memory_search",
    "hummingbot_get_info",
]

if _HUMMINGBOT_AVAILABLE:
    _logger.info("Hummingbot integration loaded")
else:
    _logger.debug("Hummingbot not available - no-op bridge")
