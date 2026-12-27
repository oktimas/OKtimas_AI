"""entsoe-py integration for OKTIMAS.

entsoe-py (unverified) [835] — optional Python package bridge with OKTIMAS memory.
https://github.com/fboerman/entsoe-py

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ENTSOE_PY_AVAILABLE = False
_ENTSOE_PY_IMPORT_ERROR = None
try:
    import entsoe  # type: ignore
    _ENTSOE_PY_AVAILABLE = True
    _ENTSOE_PY_IMPORT_ERROR = None
except BaseException as exc:
    _ENTSOE_PY_AVAILABLE = False
    _ENTSOE_PY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.entsoe_py")
_ENV_REQUIRED = ()


def is_entsoe_py_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ENTSOE_PY_AVAILABLE


def entsoe_py_memory_add(text: str, namespace: str = "entsoe_py") -> str:
    """Store a note in the OKTIMAS memory layer under the entsoe-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def entsoe_py_memory_search(query: str, namespace: str = "entsoe_py", k: int = 3) -> list:
    """Search OKTIMAS memory for entsoe-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def entsoe_py_get_info() -> dict:
    """Return entsoe-py integration info for discovery/registry."""
    info = {
        "name": "entsoe-py",
        "repo": "https://github.com/fboerman/entsoe-py",
        "license": "unverified",
        "package": "entsoe-py",
        "available": _ENTSOE_PY_AVAILABLE,
        "load_error": _ENTSOE_PY_IMPORT_ERROR,
        "capabilities": [
            "is_entsoe_py_available",
            "entsoe_py_memory_add",
            "entsoe_py_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_entsoe_py_available",
    "entsoe_py_memory_add",
    "entsoe_py_memory_search",
    "entsoe_py_get_info",
]

if _ENTSOE_PY_AVAILABLE:
    _logger.info("entsoe-py integration loaded")
else:
    _logger.debug("entsoe-py not available - no-op bridge")
