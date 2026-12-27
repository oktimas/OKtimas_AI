"""pemistahl/lingua-py integration for OKTIMAS.

pemistahl/lingua-py (Apache Software License) [1102] — optional Python package bridge with OKTIMAS memory.
https://github.com/pemistahl/lingua-py

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LINGUA_PY_AVAILABLE = False
_LINGUA_PY_IMPORT_ERROR = None
try:
    import lingua  # type: ignore
    _LINGUA_PY_AVAILABLE = True
    _LINGUA_PY_IMPORT_ERROR = None
except BaseException as exc:
    _LINGUA_PY_AVAILABLE = False
    _LINGUA_PY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.lingua_py")
_ENV_REQUIRED = ()


def is_lingua_py_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LINGUA_PY_AVAILABLE


def lingua_py_memory_add(text: str, namespace: str = "lingua_py") -> str:
    """Store a note in the OKTIMAS memory layer under the pemistahl/lingua-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lingua_py_memory_search(query: str, namespace: str = "lingua_py", k: int = 3) -> list:
    """Search OKTIMAS memory for pemistahl/lingua-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lingua_py_get_info() -> dict:
    """Return pemistahl/lingua-py integration info for discovery/registry."""
    info = {
        "name": "pemistahl/lingua-py",
        "repo": "https://github.com/pemistahl/lingua-py",
        "license": "Apache Software License",
        "package": "lingua-language-detector",
        "available": _LINGUA_PY_AVAILABLE,
        "load_error": _LINGUA_PY_IMPORT_ERROR,
        "capabilities": [
            "is_lingua_py_available",
            "lingua_py_memory_add",
            "lingua_py_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_lingua_py_available",
    "lingua_py_memory_add",
    "lingua_py_memory_search",
    "lingua_py_get_info",
]

if _LINGUA_PY_AVAILABLE:
    _logger.info("pemistahl/lingua-py integration loaded")
else:
    _logger.debug("pemistahl/lingua-py not available - no-op bridge")
