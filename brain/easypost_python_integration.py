"""easypost-python integration for OKTIMAS.

easypost-python (MIT License) [1612] — optional Python package bridge with OKTIMAS memory.
https://github.com/EasyPost/easypost-python

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_EASYPOST_PYTHON_AVAILABLE = False
_EASYPOST_PYTHON_IMPORT_ERROR = None
try:
    import easypost  # type: ignore
    _EASYPOST_PYTHON_AVAILABLE = True
    _EASYPOST_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _EASYPOST_PYTHON_AVAILABLE = False
    _EASYPOST_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.easypost_python")
_ENV_REQUIRED = ()


def is_easypost_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _EASYPOST_PYTHON_AVAILABLE


def easypost_python_memory_add(text: str, namespace: str = "easypost_python") -> str:
    """Store a note in the OKTIMAS memory layer under the easypost-python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def easypost_python_memory_search(query: str, namespace: str = "easypost_python", k: int = 3) -> list:
    """Search OKTIMAS memory for easypost-python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def easypost_python_get_info() -> dict:
    """Return easypost-python integration info for discovery/registry."""
    info = {
        "name": "easypost-python",
        "repo": "https://github.com/EasyPost/easypost-python",
        "license": "MIT License",
        "package": "easypost",
        "available": _EASYPOST_PYTHON_AVAILABLE,
        "load_error": _EASYPOST_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_easypost_python_available",
            "easypost_python_memory_add",
            "easypost_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_easypost_python_available",
    "easypost_python_memory_add",
    "easypost_python_memory_search",
    "easypost_python_get_info",
]

if _EASYPOST_PYTHON_AVAILABLE:
    _logger.info("easypost-python integration loaded")
else:
    _logger.debug("easypost-python not available - no-op bridge")
