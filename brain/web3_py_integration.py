"""web3.py integration for OKTIMAS.

web3.py (unverified) [621] — optional Python package bridge with OKTIMAS memory.
https://github.com/ApeWorX/web3.py

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_WEB3_PY_AVAILABLE = False
_WEB3_PY_IMPORT_ERROR = None
try:
    import web3  # type: ignore
    _WEB3_PY_AVAILABLE = True
    _WEB3_PY_IMPORT_ERROR = None
except BaseException as exc:
    _WEB3_PY_AVAILABLE = False
    _WEB3_PY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.web3_py")
_ENV_REQUIRED = ()


def is_web3_py_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _WEB3_PY_AVAILABLE


def web3_py_memory_add(text: str, namespace: str = "web3_py") -> str:
    """Store a note in the OKTIMAS memory layer under the web3.py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def web3_py_memory_search(query: str, namespace: str = "web3_py", k: int = 3) -> list:
    """Search OKTIMAS memory for web3.py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def web3_py_get_info() -> dict:
    """Return web3.py integration info for discovery/registry."""
    info = {
        "name": "web3.py",
        "repo": "https://github.com/ApeWorX/web3.py",
        "license": "unverified",
        "package": "web3",
        "available": _WEB3_PY_AVAILABLE,
        "load_error": _WEB3_PY_IMPORT_ERROR,
        "capabilities": [
            "is_web3_py_available",
            "web3_py_memory_add",
            "web3_py_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_web3_py_available",
    "web3_py_memory_add",
    "web3_py_memory_search",
    "web3_py_get_info",
]

if _WEB3_PY_AVAILABLE:
    _logger.info("web3.py integration loaded")
else:
    _logger.debug("web3.py not available - no-op bridge")
