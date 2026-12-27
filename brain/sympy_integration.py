"""SymPy integration for OKTIMAS.

SymPy (BSD) [1051] — optional Python package bridge with OKTIMAS memory.
https://github.com/sympy/sympy

License: BSD. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SYMPY_AVAILABLE = False
_SYMPY_IMPORT_ERROR = None
try:
    import sympy  # type: ignore
    _SYMPY_AVAILABLE = True
    _SYMPY_IMPORT_ERROR = None
except BaseException as exc:
    _SYMPY_AVAILABLE = False
    _SYMPY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.sympy")
_ENV_REQUIRED = ()


def is_sympy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SYMPY_AVAILABLE


def sympy_memory_add(text: str, namespace: str = "sympy") -> str:
    """Store a note in the OKTIMAS memory layer under the SymPy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sympy_memory_search(query: str, namespace: str = "sympy", k: int = 3) -> list:
    """Search OKTIMAS memory for SymPy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sympy_get_info() -> dict:
    """Return SymPy integration info for discovery/registry."""
    info = {
        "name": "SymPy",
        "repo": "https://github.com/sympy/sympy",
        "license": "BSD",
        "package": "sympy",
        "available": _SYMPY_AVAILABLE,
        "load_error": _SYMPY_IMPORT_ERROR,
        "capabilities": [
            "is_sympy_available",
            "sympy_memory_add",
            "sympy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_sympy_available",
    "sympy_memory_add",
    "sympy_memory_search",
    "sympy_get_info",
]

if _SYMPY_AVAILABLE:
    _logger.info("SymPy integration loaded")
else:
    _logger.debug("SymPy not available - no-op bridge")
