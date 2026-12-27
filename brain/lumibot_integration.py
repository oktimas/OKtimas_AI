"""Lumibot integration for OKTIMAS.

Lumibot (GPL-3.0) [591] — optional Python package bridge with OKTIMAS memory.
https://github.com/Lumiwealth/lumibot

License: GPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LUMIBOT_AVAILABLE = False
_LUMIBOT_IMPORT_ERROR = None
try:
    import lumibot  # type: ignore
    _LUMIBOT_AVAILABLE = True
    _LUMIBOT_IMPORT_ERROR = None
except BaseException as exc:
    _LUMIBOT_AVAILABLE = False
    _LUMIBOT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.lumibot")
_ENV_REQUIRED = ()


def is_lumibot_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LUMIBOT_AVAILABLE


def lumibot_memory_add(text: str, namespace: str = "lumibot") -> str:
    """Store a note in the OKTIMAS memory layer under the Lumibot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lumibot_memory_search(query: str, namespace: str = "lumibot", k: int = 3) -> list:
    """Search OKTIMAS memory for Lumibot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lumibot_get_info() -> dict:
    """Return Lumibot integration info for discovery/registry."""
    info = {
        "name": "Lumibot",
        "repo": "https://github.com/Lumiwealth/lumibot",
        "license": "GPL-3.0",
        "package": "lumibot",
        "available": _LUMIBOT_AVAILABLE,
        "load_error": _LUMIBOT_IMPORT_ERROR,
        "capabilities": [
            "is_lumibot_available",
            "lumibot_memory_add",
            "lumibot_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_lumibot_available",
    "lumibot_memory_add",
    "lumibot_memory_search",
    "lumibot_get_info",
]

if _LUMIBOT_AVAILABLE:
    _logger.info("Lumibot integration loaded")
else:
    _logger.debug("Lumibot not available - no-op bridge")
