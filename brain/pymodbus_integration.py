"""pymodbus integration for OKTIMAS.

pymodbus (BSD-3-Clause) [810] — optional Python package bridge with OKTIMAS memory.
https://github.com/pymodbus-dev/pymodbus

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYMODBUS_AVAILABLE = False
_PYMODBUS_IMPORT_ERROR = None
try:
    import pymodbus  # type: ignore
    _PYMODBUS_AVAILABLE = True
    _PYMODBUS_IMPORT_ERROR = None
except BaseException as exc:
    _PYMODBUS_AVAILABLE = False
    _PYMODBUS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pymodbus")
_ENV_REQUIRED = ()


def is_pymodbus_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYMODBUS_AVAILABLE


def pymodbus_memory_add(text: str, namespace: str = "pymodbus") -> str:
    """Store a note in the OKTIMAS memory layer under the pymodbus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pymodbus_memory_search(query: str, namespace: str = "pymodbus", k: int = 3) -> list:
    """Search OKTIMAS memory for pymodbus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pymodbus_get_info() -> dict:
    """Return pymodbus integration info for discovery/registry."""
    info = {
        "name": "pymodbus",
        "repo": "https://github.com/pymodbus-dev/pymodbus",
        "license": "BSD-3-Clause",
        "package": "pymodbus",
        "available": _PYMODBUS_AVAILABLE,
        "load_error": _PYMODBUS_IMPORT_ERROR,
        "capabilities": [
            "is_pymodbus_available",
            "pymodbus_memory_add",
            "pymodbus_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pymodbus_available",
    "pymodbus_memory_add",
    "pymodbus_memory_search",
    "pymodbus_get_info",
]

if _PYMODBUS_AVAILABLE:
    _logger.info("pymodbus integration loaded")
else:
    _logger.debug("pymodbus not available - no-op bridge")
