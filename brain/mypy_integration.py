"""mypy integration for OKTIMAS.

mypy (unverified) [484] — optional Python package bridge with OKTIMAS memory.
https://github.com/python/mypy

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MYPY_AVAILABLE = False
_MYPY_IMPORT_ERROR = None
try:
    import mypy  # type: ignore
    _MYPY_AVAILABLE = True
    _MYPY_IMPORT_ERROR = None
except BaseException as exc:
    _MYPY_AVAILABLE = False
    _MYPY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mypy")
_ENV_REQUIRED = ()


def is_mypy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MYPY_AVAILABLE


def mypy_memory_add(text: str, namespace: str = "mypy") -> str:
    """Store a note in the OKTIMAS memory layer under the mypy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mypy_memory_search(query: str, namespace: str = "mypy", k: int = 3) -> list:
    """Search OKTIMAS memory for mypy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mypy_get_info() -> dict:
    """Return mypy integration info for discovery/registry."""
    info = {
        "name": "mypy",
        "repo": "https://github.com/python/mypy",
        "license": "unverified",
        "package": "mypy",
        "available": _MYPY_AVAILABLE,
        "load_error": _MYPY_IMPORT_ERROR,
        "capabilities": [
            "is_mypy_available",
            "mypy_memory_add",
            "mypy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mypy_available",
    "mypy_memory_add",
    "mypy_memory_search",
    "mypy_get_info",
]

if _MYPY_AVAILABLE:
    _logger.info("mypy integration loaded")
else:
    _logger.debug("mypy not available - no-op bridge")
