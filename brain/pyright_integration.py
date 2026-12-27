"""Pyright integration for OKTIMAS.

Pyright (MIT) [485] — optional Python package bridge with OKTIMAS memory.
https://github.com/microsoft/pyright

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYRIGHT_AVAILABLE = False
_PYRIGHT_IMPORT_ERROR = None
try:
    import pyright  # type: ignore
    _PYRIGHT_AVAILABLE = True
    _PYRIGHT_IMPORT_ERROR = None
except BaseException as exc:
    _PYRIGHT_AVAILABLE = False
    _PYRIGHT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyright")
_ENV_REQUIRED = ()


def is_pyright_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYRIGHT_AVAILABLE


def pyright_memory_add(text: str, namespace: str = "pyright") -> str:
    """Store a note in the OKTIMAS memory layer under the Pyright namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyright_memory_search(query: str, namespace: str = "pyright", k: int = 3) -> list:
    """Search OKTIMAS memory for Pyright notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyright_get_info() -> dict:
    """Return Pyright integration info for discovery/registry."""
    info = {
        "name": "Pyright",
        "repo": "https://github.com/microsoft/pyright",
        "license": "MIT",
        "package": "pyright",
        "available": _PYRIGHT_AVAILABLE,
        "load_error": _PYRIGHT_IMPORT_ERROR,
        "capabilities": [
            "is_pyright_available",
            "pyright_memory_add",
            "pyright_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyright_available",
    "pyright_memory_add",
    "pyright_memory_search",
    "pyright_get_info",
]

if _PYRIGHT_AVAILABLE:
    _logger.info("Pyright integration loaded")
else:
    _logger.debug("Pyright not available - no-op bridge")
