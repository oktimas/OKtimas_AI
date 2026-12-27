"""xero-py integration for OKTIMAS.

xero-py (MIT license) [1551] — optional Python package bridge with OKTIMAS memory.
https://github.com/XeroAPI/xero-python

License: MIT license. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_XERO_PYTHON_AVAILABLE = False
_XERO_PYTHON_IMPORT_ERROR = None
try:
    import xero  # type: ignore
    _XERO_PYTHON_AVAILABLE = True
    _XERO_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _XERO_PYTHON_AVAILABLE = False
    _XERO_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.xero_python")
_ENV_REQUIRED = ()


def is_xero_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _XERO_PYTHON_AVAILABLE


def xero_python_memory_add(text: str, namespace: str = "xero_python") -> str:
    """Store a note in the OKTIMAS memory layer under the xero-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xero_python_memory_search(query: str, namespace: str = "xero_python", k: int = 3) -> list:
    """Search OKTIMAS memory for xero-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xero_python_get_info() -> dict:
    """Return xero-py integration info for discovery/registry."""
    info = {
        "name": "xero-py",
        "repo": "https://github.com/XeroAPI/xero-python",
        "license": "MIT license",
        "package": "xero-python",
        "available": _XERO_PYTHON_AVAILABLE,
        "load_error": _XERO_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_xero_python_available",
            "xero_python_memory_add",
            "xero_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_xero_python_available",
    "xero_python_memory_add",
    "xero_python_memory_search",
    "xero_python_get_info",
]

if _XERO_PYTHON_AVAILABLE:
    _logger.info("xero-py integration loaded")
else:
    _logger.debug("xero-py not available - no-op bridge")
