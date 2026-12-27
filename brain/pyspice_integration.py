"""PySpice-org/PySpice integration for OKTIMAS.

PySpice-org/PySpice (GPLv3) [1261] — optional Python package bridge with OKTIMAS memory.
https://github.com/PySpice-org/PySpice

License: GPLv3. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYSPICE_AVAILABLE = False
_PYSPICE_IMPORT_ERROR = None
try:
    import PySpice  # type: ignore
    _PYSPICE_AVAILABLE = True
    _PYSPICE_IMPORT_ERROR = None
except BaseException as exc:
    _PYSPICE_AVAILABLE = False
    _PYSPICE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyspice")
_ENV_REQUIRED = ()


def is_pyspice_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYSPICE_AVAILABLE


def pyspice_memory_add(text: str, namespace: str = "pyspice") -> str:
    """Store a note in the OKTIMAS memory layer under the PySpice-org/PySpice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyspice_memory_search(query: str, namespace: str = "pyspice", k: int = 3) -> list:
    """Search OKTIMAS memory for PySpice-org/PySpice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyspice_get_info() -> dict:
    """Return PySpice-org/PySpice integration info for discovery/registry."""
    info = {
        "name": "PySpice-org/PySpice",
        "repo": "https://github.com/PySpice-org/PySpice",
        "license": "GPLv3",
        "package": "PySpice",
        "available": _PYSPICE_AVAILABLE,
        "load_error": _PYSPICE_IMPORT_ERROR,
        "capabilities": [
            "is_pyspice_available",
            "pyspice_memory_add",
            "pyspice_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyspice_available",
    "pyspice_memory_add",
    "pyspice_memory_search",
    "pyspice_get_info",
]

if _PYSPICE_AVAILABLE:
    _logger.info("PySpice-org/PySpice integration loaded")
else:
    _logger.debug("PySpice-org/PySpice not available - no-op bridge")
