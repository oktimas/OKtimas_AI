"""plaid-py integration for OKTIMAS.

plaid-py (MIT) [1553] — optional Python package bridge with OKTIMAS memory.
https://github.com/plaid/plaid-python

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PLAID_PYTHON_AVAILABLE = False
_PLAID_PYTHON_IMPORT_ERROR = None
try:
    import plaid_python  # type: ignore
    _PLAID_PYTHON_AVAILABLE = True
    _PLAID_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _PLAID_PYTHON_AVAILABLE = False
    _PLAID_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.plaid_python")
_ENV_REQUIRED = ()


def is_plaid_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PLAID_PYTHON_AVAILABLE


def plaid_python_memory_add(text: str, namespace: str = "plaid_python") -> str:
    """Store a note in the OKTIMAS memory layer under the plaid-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def plaid_python_memory_search(query: str, namespace: str = "plaid_python", k: int = 3) -> list:
    """Search OKTIMAS memory for plaid-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def plaid_python_get_info() -> dict:
    """Return plaid-py integration info for discovery/registry."""
    info = {
        "name": "plaid-py",
        "repo": "https://github.com/plaid/plaid-python",
        "license": "MIT",
        "package": "plaid-python",
        "available": _PLAID_PYTHON_AVAILABLE,
        "load_error": _PLAID_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_plaid_python_available",
            "plaid_python_memory_add",
            "plaid_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_plaid_python_available",
    "plaid_python_memory_add",
    "plaid_python_memory_search",
    "plaid_python_get_info",
]

if _PLAID_PYTHON_AVAILABLE:
    _logger.info("plaid-py integration loaded")
else:
    _logger.debug("plaid-py not available - no-op bridge")
