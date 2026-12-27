"""python-quickbooks integration for OKTIMAS.

python-quickbooks (MIT) [1552] — optional Python package bridge with OKTIMAS memory.
https://github.com/routablehq/python-quickbooks

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYTHON_QUICKBOOKS_AVAILABLE = False
_PYTHON_QUICKBOOKS_IMPORT_ERROR = None
try:
    import python_quickbooks  # type: ignore
    _PYTHON_QUICKBOOKS_AVAILABLE = True
    _PYTHON_QUICKBOOKS_IMPORT_ERROR = None
except BaseException as exc:
    _PYTHON_QUICKBOOKS_AVAILABLE = False
    _PYTHON_QUICKBOOKS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.python_quickbooks")
_ENV_REQUIRED = ()


def is_python_quickbooks_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYTHON_QUICKBOOKS_AVAILABLE


def python_quickbooks_memory_add(text: str, namespace: str = "python_quickbooks") -> str:
    """Store a note in the OKTIMAS memory layer under the python-quickbooks namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def python_quickbooks_memory_search(query: str, namespace: str = "python_quickbooks", k: int = 3) -> list:
    """Search OKTIMAS memory for python-quickbooks notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def python_quickbooks_get_info() -> dict:
    """Return python-quickbooks integration info for discovery/registry."""
    info = {
        "name": "python-quickbooks",
        "repo": "https://github.com/routablehq/python-quickbooks",
        "license": "MIT",
        "package": "python-quickbooks",
        "available": _PYTHON_QUICKBOOKS_AVAILABLE,
        "load_error": _PYTHON_QUICKBOOKS_IMPORT_ERROR,
        "capabilities": [
            "is_python_quickbooks_available",
            "python_quickbooks_memory_add",
            "python_quickbooks_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_python_quickbooks_available",
    "python_quickbooks_memory_add",
    "python_quickbooks_memory_search",
    "python_quickbooks_get_info",
]

if _PYTHON_QUICKBOOKS_AVAILABLE:
    _logger.info("python-quickbooks integration loaded")
else:
    _logger.debug("python-quickbooks not available - no-op bridge")
