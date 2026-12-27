"""pyfolio integration for OKTIMAS.

pyfolio (Apache License, Version 2.0) [584] — optional Python package bridge with OKTIMAS memory.
https://github.com/quantopian/pyfolio

License: Apache License, Version 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYFOLIO_AVAILABLE = False
_PYFOLIO_IMPORT_ERROR = None
try:
    import pyfolio  # type: ignore
    _PYFOLIO_AVAILABLE = True
    _PYFOLIO_IMPORT_ERROR = None
except BaseException as exc:
    _PYFOLIO_AVAILABLE = False
    _PYFOLIO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyfolio")
_ENV_REQUIRED = ()


def is_pyfolio_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYFOLIO_AVAILABLE


def pyfolio_memory_add(text: str, namespace: str = "pyfolio") -> str:
    """Store a note in the OKTIMAS memory layer under the pyfolio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyfolio_memory_search(query: str, namespace: str = "pyfolio", k: int = 3) -> list:
    """Search OKTIMAS memory for pyfolio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyfolio_get_info() -> dict:
    """Return pyfolio integration info for discovery/registry."""
    info = {
        "name": "pyfolio",
        "repo": "https://github.com/quantopian/pyfolio",
        "license": "Apache License, Version 2.0",
        "package": "pyfolio",
        "available": _PYFOLIO_AVAILABLE,
        "load_error": _PYFOLIO_IMPORT_ERROR,
        "capabilities": [
            "is_pyfolio_available",
            "pyfolio_memory_add",
            "pyfolio_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyfolio_available",
    "pyfolio_memory_add",
    "pyfolio_memory_search",
    "pyfolio_get_info",
]

if _PYFOLIO_AVAILABLE:
    _logger.info("pyfolio integration loaded")
else:
    _logger.debug("pyfolio not available - no-op bridge")
