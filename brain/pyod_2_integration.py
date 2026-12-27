"""pyod integration for OKTIMAS.

pyod (unverified) [1561] — optional Python package bridge with OKTIMAS memory.
https://github.com/yzhao062/pyod

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYOD_2_AVAILABLE = False
_PYOD_2_IMPORT_ERROR = None
try:
    import pyod  # type: ignore
    _PYOD_2_AVAILABLE = True
    _PYOD_2_IMPORT_ERROR = None
except BaseException as exc:
    _PYOD_2_AVAILABLE = False
    _PYOD_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyod_2")
_ENV_REQUIRED = ()


def is_pyod_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYOD_2_AVAILABLE


def pyod_2_memory_add(text: str, namespace: str = "pyod_2") -> str:
    """Store a note in the OKTIMAS memory layer under the pyod namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyod_2_memory_search(query: str, namespace: str = "pyod_2", k: int = 3) -> list:
    """Search OKTIMAS memory for pyod notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyod_2_get_info() -> dict:
    """Return pyod integration info for discovery/registry."""
    info = {
        "name": "pyod",
        "repo": "https://github.com/yzhao062/pyod",
        "license": "unverified",
        "package": "pyod",
        "available": _PYOD_2_AVAILABLE,
        "load_error": _PYOD_2_IMPORT_ERROR,
        "capabilities": [
            "is_pyod_2_available",
            "pyod_2_memory_add",
            "pyod_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyod_2_available",
    "pyod_2_memory_add",
    "pyod_2_memory_search",
    "pyod_2_get_info",
]

if _PYOD_2_AVAILABLE:
    _logger.info("pyod integration loaded")
else:
    _logger.debug("pyod not available - no-op bridge")
