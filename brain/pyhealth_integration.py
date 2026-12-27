"""PyHealth integration for OKTIMAS.

PyHealth (BSD-3-Clause) [970] — optional Python package bridge with OKTIMAS memory.
https://github.com/sunlabuiuc/PyHealth

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYHEALTH_AVAILABLE = False
_PYHEALTH_IMPORT_ERROR = None
try:
    import pyhealth  # type: ignore
    _PYHEALTH_AVAILABLE = True
    _PYHEALTH_IMPORT_ERROR = None
except BaseException as exc:
    _PYHEALTH_AVAILABLE = False
    _PYHEALTH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyhealth")
_ENV_REQUIRED = ()


def is_pyhealth_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYHEALTH_AVAILABLE


def pyhealth_memory_add(text: str, namespace: str = "pyhealth") -> str:
    """Store a note in the OKTIMAS memory layer under the PyHealth namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyhealth_memory_search(query: str, namespace: str = "pyhealth", k: int = 3) -> list:
    """Search OKTIMAS memory for PyHealth notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyhealth_get_info() -> dict:
    """Return PyHealth integration info for discovery/registry."""
    info = {
        "name": "PyHealth",
        "repo": "https://github.com/sunlabuiuc/PyHealth",
        "license": "BSD-3-Clause",
        "package": "pyhealth",
        "available": _PYHEALTH_AVAILABLE,
        "load_error": _PYHEALTH_IMPORT_ERROR,
        "capabilities": [
            "is_pyhealth_available",
            "pyhealth_memory_add",
            "pyhealth_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyhealth_available",
    "pyhealth_memory_add",
    "pyhealth_memory_search",
    "pyhealth_get_info",
]

if _PYHEALTH_AVAILABLE:
    _logger.info("PyHealth integration loaded")
else:
    _logger.debug("PyHealth not available - no-op bridge")
