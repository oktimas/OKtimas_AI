"""alpaca-py integration for OKTIMAS.

alpaca-py (Apache-2.0) [593] — optional Python package bridge with OKTIMAS memory.
https://github.com/alpacahq/alpaca-py

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ALPACA_PY_AVAILABLE = False
_ALPACA_PY_IMPORT_ERROR = None
try:
    import alpaca  # type: ignore
    _ALPACA_PY_AVAILABLE = True
    _ALPACA_PY_IMPORT_ERROR = None
except BaseException as exc:
    _ALPACA_PY_AVAILABLE = False
    _ALPACA_PY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.alpaca_py")
_ENV_REQUIRED = ()


def is_alpaca_py_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ALPACA_PY_AVAILABLE


def alpaca_py_memory_add(text: str, namespace: str = "alpaca_py") -> str:
    """Store a note in the OKTIMAS memory layer under the alpaca-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def alpaca_py_memory_search(query: str, namespace: str = "alpaca_py", k: int = 3) -> list:
    """Search OKTIMAS memory for alpaca-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def alpaca_py_get_info() -> dict:
    """Return alpaca-py integration info for discovery/registry."""
    info = {
        "name": "alpaca-py",
        "repo": "https://github.com/alpacahq/alpaca-py",
        "license": "Apache-2.0",
        "package": "alpaca-py",
        "available": _ALPACA_PY_AVAILABLE,
        "load_error": _ALPACA_PY_IMPORT_ERROR,
        "capabilities": [
            "is_alpaca_py_available",
            "alpaca_py_memory_add",
            "alpaca_py_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_alpaca_py_available",
    "alpaca_py_memory_add",
    "alpaca_py_memory_search",
    "alpaca_py_get_info",
]

if _ALPACA_PY_AVAILABLE:
    _logger.info("alpaca-py integration loaded")
else:
    _logger.debug("alpaca-py not available - no-op bridge")
