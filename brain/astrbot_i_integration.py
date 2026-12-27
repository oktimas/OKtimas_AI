"""AstrBot integration for OKTIMAS.

AstrBot (AGPL-3.0) [27] — optional Python package bridge with OKTIMAS memory.
https://github.com/AstrBotDevs/AstrBot

License: AGPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ASTRBOT_I_AVAILABLE = False
_ASTRBOT_I_IMPORT_ERROR = None
try:
    import astrbot  # type: ignore
    _ASTRBOT_I_AVAILABLE = True
    _ASTRBOT_I_IMPORT_ERROR = None
except BaseException as exc:
    _ASTRBOT_I_AVAILABLE = False
    _ASTRBOT_I_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.astrbot_i")
_ENV_REQUIRED = ('ASTRBOT_I_URL',)


def is_astrbot_i_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ASTRBOT_I_AVAILABLE


def astrbot_i_memory_add(text: str, namespace: str = "astrbot_i") -> str:
    """Store a note in the OKTIMAS memory layer under the AstrBot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def astrbot_i_memory_search(query: str, namespace: str = "astrbot_i", k: int = 3) -> list:
    """Search OKTIMAS memory for AstrBot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def astrbot_i_get_info() -> dict:
    """Return AstrBot integration info for discovery/registry."""
    info = {
        "name": "AstrBot",
        "repo": "https://github.com/AstrBotDevs/AstrBot",
        "license": "AGPL-3.0",
        "package": "AstrBot",
        "available": _ASTRBOT_I_AVAILABLE,
        "load_error": _ASTRBOT_I_IMPORT_ERROR,
        "capabilities": [
            "is_astrbot_i_available",
            "astrbot_i_memory_add",
            "astrbot_i_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_astrbot_i_available",
    "astrbot_i_memory_add",
    "astrbot_i_memory_search",
    "astrbot_i_get_info",
]

if _ASTRBOT_I_AVAILABLE:
    _logger.info("AstrBot integration loaded")
else:
    _logger.debug("AstrBot not available - no-op bridge")
