"""OctoBot integration for OKTIMAS.

OctoBot (GPL-3.0) [509] — optional Python package bridge with OKTIMAS memory.
https://github.com/Drakkar-Software/OctoBot

License: GPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OCTOBOT_AVAILABLE = False
_OCTOBOT_IMPORT_ERROR = None
try:
    import octobot  # type: ignore
    _OCTOBOT_AVAILABLE = True
    _OCTOBOT_IMPORT_ERROR = None
except BaseException as exc:
    _OCTOBOT_AVAILABLE = False
    _OCTOBOT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.octobot")
_ENV_REQUIRED = ('OCTOBOT_URL',)


def is_octobot_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OCTOBOT_AVAILABLE


def octobot_memory_add(text: str, namespace: str = "octobot") -> str:
    """Store a note in the OKTIMAS memory layer under the OctoBot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def octobot_memory_search(query: str, namespace: str = "octobot", k: int = 3) -> list:
    """Search OKTIMAS memory for OctoBot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def octobot_get_info() -> dict:
    """Return OctoBot integration info for discovery/registry."""
    info = {
        "name": "OctoBot",
        "repo": "https://github.com/Drakkar-Software/OctoBot",
        "license": "GPL-3.0",
        "package": "octobot",
        "available": _OCTOBOT_AVAILABLE,
        "load_error": _OCTOBOT_IMPORT_ERROR,
        "capabilities": [
            "is_octobot_available",
            "octobot_memory_add",
            "octobot_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_octobot_available",
    "octobot_memory_add",
    "octobot_memory_search",
    "octobot_get_info",
]

if _OCTOBOT_AVAILABLE:
    _logger.info("OctoBot integration loaded")
else:
    _logger.debug("OctoBot not available - no-op bridge")
