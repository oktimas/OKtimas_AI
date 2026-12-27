"""AutoCua integration for OKTIMAS.

AutoCua (MIT) [136] — optional Python package bridge with OKTIMAS memory.
https://github.com/ComputerUseAgent/AutoCua

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AUTOCUA_AVAILABLE = False
_AUTOCUA_IMPORT_ERROR = None
try:
    import autocua  # type: ignore
    _AUTOCUA_AVAILABLE = True
    _AUTOCUA_IMPORT_ERROR = None
except BaseException as exc:
    _AUTOCUA_AVAILABLE = False
    _AUTOCUA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.autocua")
_ENV_REQUIRED = ('AUTOCUA_URL',)


def is_autocua_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AUTOCUA_AVAILABLE


def autocua_memory_add(text: str, namespace: str = "autocua") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoCua namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autocua_memory_search(query: str, namespace: str = "autocua", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoCua notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autocua_get_info() -> dict:
    """Return AutoCua integration info for discovery/registry."""
    info = {
        "name": "AutoCua",
        "repo": "https://github.com/ComputerUseAgent/AutoCua",
        "license": "MIT",
        "package": "AutoCua",
        "available": _AUTOCUA_AVAILABLE,
        "load_error": _AUTOCUA_IMPORT_ERROR,
        "capabilities": [
            "is_autocua_available",
            "autocua_memory_add",
            "autocua_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_autocua_available",
    "autocua_memory_add",
    "autocua_memory_search",
    "autocua_get_info",
]

if _AUTOCUA_AVAILABLE:
    _logger.info("AutoCua integration loaded")
else:
    _logger.debug("AutoCua not available - no-op bridge")
