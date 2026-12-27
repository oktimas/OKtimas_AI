"""lmfit/lmfit-py integration for OKTIMAS.

lmfit/lmfit-py (unverified) [1303] — optional Python package bridge with OKTIMAS memory.
https://github.com/lmfit/lmfit-py

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LMFIT_PY_AVAILABLE = False
_LMFIT_PY_IMPORT_ERROR = None
try:
    import lmfit  # type: ignore
    _LMFIT_PY_AVAILABLE = True
    _LMFIT_PY_IMPORT_ERROR = None
except BaseException as exc:
    _LMFIT_PY_AVAILABLE = False
    _LMFIT_PY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.lmfit_py")
_ENV_REQUIRED = ()


def is_lmfit_py_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LMFIT_PY_AVAILABLE


def lmfit_py_memory_add(text: str, namespace: str = "lmfit_py") -> str:
    """Store a note in the OKTIMAS memory layer under the lmfit/lmfit-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lmfit_py_memory_search(query: str, namespace: str = "lmfit_py", k: int = 3) -> list:
    """Search OKTIMAS memory for lmfit/lmfit-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lmfit_py_get_info() -> dict:
    """Return lmfit/lmfit-py integration info for discovery/registry."""
    info = {
        "name": "lmfit/lmfit-py",
        "repo": "https://github.com/lmfit/lmfit-py",
        "license": "unverified",
        "package": "lmfit",
        "available": _LMFIT_PY_AVAILABLE,
        "load_error": _LMFIT_PY_IMPORT_ERROR,
        "capabilities": [
            "is_lmfit_py_available",
            "lmfit_py_memory_add",
            "lmfit_py_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_lmfit_py_available",
    "lmfit_py_memory_add",
    "lmfit_py_memory_search",
    "lmfit_py_get_info",
]

if _LMFIT_PY_AVAILABLE:
    _logger.info("lmfit/lmfit-py integration loaded")
else:
    _logger.debug("lmfit/lmfit-py not available - no-op bridge")
