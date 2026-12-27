"""wfdb-python integration for OKTIMAS.

wfdb-python (unverified) [944] — optional Python package bridge with OKTIMAS memory.
https://github.com/MIT-LCP/wfdb-python

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_WFDB_PYTHON_AVAILABLE = False
_WFDB_PYTHON_IMPORT_ERROR = None
try:
    import wfdb  # type: ignore
    _WFDB_PYTHON_AVAILABLE = True
    _WFDB_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _WFDB_PYTHON_AVAILABLE = False
    _WFDB_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.wfdb_python")
_ENV_REQUIRED = ()


def is_wfdb_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _WFDB_PYTHON_AVAILABLE


def wfdb_python_memory_add(text: str, namespace: str = "wfdb_python") -> str:
    """Store a note in the OKTIMAS memory layer under the wfdb-python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wfdb_python_memory_search(query: str, namespace: str = "wfdb_python", k: int = 3) -> list:
    """Search OKTIMAS memory for wfdb-python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wfdb_python_get_info() -> dict:
    """Return wfdb-python integration info for discovery/registry."""
    info = {
        "name": "wfdb-python",
        "repo": "https://github.com/MIT-LCP/wfdb-python",
        "license": "unverified",
        "package": "wfdb",
        "available": _WFDB_PYTHON_AVAILABLE,
        "load_error": _WFDB_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_wfdb_python_available",
            "wfdb_python_memory_add",
            "wfdb_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_wfdb_python_available",
    "wfdb_python_memory_add",
    "wfdb_python_memory_search",
    "wfdb_python_get_info",
]

if _WFDB_PYTHON_AVAILABLE:
    _logger.info("wfdb-python integration loaded")
else:
    _logger.debug("wfdb-python not available - no-op bridge")
