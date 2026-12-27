"""pyrit integration for OKTIMAS.

pyrit (unverified) [1486] — optional Python package bridge with OKTIMAS memory.
https://github.com/Azure/PyRIT

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYRIT_AVAILABLE = False
_PYRIT_IMPORT_ERROR = None
try:
    import pyrit  # type: ignore
    _PYRIT_AVAILABLE = True
    _PYRIT_IMPORT_ERROR = None
except BaseException as exc:
    _PYRIT_AVAILABLE = False
    _PYRIT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyrit")
_ENV_REQUIRED = ()


def is_pyrit_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYRIT_AVAILABLE


def pyrit_memory_add(text: str, namespace: str = "pyrit") -> str:
    """Store a note in the OKTIMAS memory layer under the pyrit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyrit_memory_search(query: str, namespace: str = "pyrit", k: int = 3) -> list:
    """Search OKTIMAS memory for pyrit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyrit_get_info() -> dict:
    """Return pyrit integration info for discovery/registry."""
    info = {
        "name": "pyrit",
        "repo": "https://github.com/Azure/PyRIT",
        "license": "unverified",
        "package": "pyrit",
        "available": _PYRIT_AVAILABLE,
        "load_error": _PYRIT_IMPORT_ERROR,
        "capabilities": [
            "is_pyrit_available",
            "pyrit_memory_add",
            "pyrit_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyrit_available",
    "pyrit_memory_add",
    "pyrit_memory_search",
    "pyrit_get_info",
]

if _PYRIT_AVAILABLE:
    _logger.info("pyrit integration loaded")
else:
    _logger.debug("pyrit not available - no-op bridge")
