"""Botasaurus integration for OKTIMAS.

Botasaurus (MIT) [33] — optional Python package bridge with OKTIMAS memory.
https://github.com/omkarcloud/botasaurus

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BOTASAURUS_AVAILABLE = False
_BOTASAURUS_IMPORT_ERROR = None
try:
    import botasaurus  # type: ignore
    _BOTASAURUS_AVAILABLE = True
    _BOTASAURUS_IMPORT_ERROR = None
except BaseException as exc:
    _BOTASAURUS_AVAILABLE = False
    _BOTASAURUS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.botasaurus")
_ENV_REQUIRED = ('BOTASAURUS_URL',)


def is_botasaurus_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BOTASAURUS_AVAILABLE


def botasaurus_memory_add(text: str, namespace: str = "botasaurus") -> str:
    """Store a note in the OKTIMAS memory layer under the Botasaurus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def botasaurus_memory_search(query: str, namespace: str = "botasaurus", k: int = 3) -> list:
    """Search OKTIMAS memory for Botasaurus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def botasaurus_get_info() -> dict:
    """Return Botasaurus integration info for discovery/registry."""
    info = {
        "name": "Botasaurus",
        "repo": "https://github.com/omkarcloud/botasaurus",
        "license": "MIT",
        "package": "botasaurus",
        "available": _BOTASAURUS_AVAILABLE,
        "load_error": _BOTASAURUS_IMPORT_ERROR,
        "capabilities": [
            "is_botasaurus_available",
            "botasaurus_memory_add",
            "botasaurus_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_botasaurus_available",
    "botasaurus_memory_add",
    "botasaurus_memory_search",
    "botasaurus_get_info",
]

if _BOTASAURUS_AVAILABLE:
    _logger.info("Botasaurus integration loaded")
else:
    _logger.debug("Botasaurus not available - no-op bridge")
