"""pyalex integration for OKTIMAS.

pyalex (MIT) [1037] — optional Python package bridge with OKTIMAS memory.
https://github.com/J535D165/pyalex

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYALEX_AVAILABLE = False
_PYALEX_IMPORT_ERROR = None
try:
    import pyalex  # type: ignore
    _PYALEX_AVAILABLE = True
    _PYALEX_IMPORT_ERROR = None
except BaseException as exc:
    _PYALEX_AVAILABLE = False
    _PYALEX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyalex")
_ENV_REQUIRED = ()


def is_pyalex_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYALEX_AVAILABLE


def pyalex_memory_add(text: str, namespace: str = "pyalex") -> str:
    """Store a note in the OKTIMAS memory layer under the pyalex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyalex_memory_search(query: str, namespace: str = "pyalex", k: int = 3) -> list:
    """Search OKTIMAS memory for pyalex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyalex_get_info() -> dict:
    """Return pyalex integration info for discovery/registry."""
    info = {
        "name": "pyalex",
        "repo": "https://github.com/J535D165/pyalex",
        "license": "MIT",
        "package": "pyalex",
        "available": _PYALEX_AVAILABLE,
        "load_error": _PYALEX_IMPORT_ERROR,
        "capabilities": [
            "is_pyalex_available",
            "pyalex_memory_add",
            "pyalex_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyalex_available",
    "pyalex_memory_add",
    "pyalex_memory_search",
    "pyalex_get_info",
]

if _PYALEX_AVAILABLE:
    _logger.info("pyalex integration loaded")
else:
    _logger.debug("pyalex not available - no-op bridge")
