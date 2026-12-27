"""OpenAdapt integration for OKTIMAS.

OpenAdapt (MIT License) [14] — optional Python package bridge with OKTIMAS memory.
https://github.com/OpenAdaptAI/OpenAdapt

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENADAPT_AVAILABLE = False
_OPENADAPT_IMPORT_ERROR = None
try:
    import openadapt  # type: ignore
    _OPENADAPT_AVAILABLE = True
    _OPENADAPT_IMPORT_ERROR = None
except BaseException as exc:
    _OPENADAPT_AVAILABLE = False
    _OPENADAPT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openadapt")
_ENV_REQUIRED = ('OPENADAPT_URL',)


def is_openadapt_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENADAPT_AVAILABLE


def openadapt_memory_add(text: str, namespace: str = "openadapt") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenAdapt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openadapt_memory_search(query: str, namespace: str = "openadapt", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenAdapt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openadapt_get_info() -> dict:
    """Return OpenAdapt integration info for discovery/registry."""
    info = {
        "name": "OpenAdapt",
        "repo": "https://github.com/OpenAdaptAI/OpenAdapt",
        "license": "MIT License",
        "package": "openadapt",
        "available": _OPENADAPT_AVAILABLE,
        "load_error": _OPENADAPT_IMPORT_ERROR,
        "capabilities": [
            "is_openadapt_available",
            "openadapt_memory_add",
            "openadapt_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openadapt_available",
    "openadapt_memory_add",
    "openadapt_memory_search",
    "openadapt_get_info",
]

if _OPENADAPT_AVAILABLE:
    _logger.info("OpenAdapt integration loaded")
else:
    _logger.debug("OpenAdapt not available - no-op bridge")
