"""py-fsrs integration for OKTIMAS.

py-fsrs (MIT License) [1355] — optional Python package bridge with OKTIMAS memory.
https://github.com/open-spaced-repetition/py-fsrs

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PY_FSRS_AVAILABLE = False
_PY_FSRS_IMPORT_ERROR = None
try:
    import fsrs  # type: ignore
    _PY_FSRS_AVAILABLE = True
    _PY_FSRS_IMPORT_ERROR = None
except BaseException as exc:
    _PY_FSRS_AVAILABLE = False
    _PY_FSRS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.py_fsrs")
_ENV_REQUIRED = ()


def is_py_fsrs_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PY_FSRS_AVAILABLE


def py_fsrs_memory_add(text: str, namespace: str = "py_fsrs") -> str:
    """Store a note in the OKTIMAS memory layer under the py-fsrs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def py_fsrs_memory_search(query: str, namespace: str = "py_fsrs", k: int = 3) -> list:
    """Search OKTIMAS memory for py-fsrs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def py_fsrs_get_info() -> dict:
    """Return py-fsrs integration info for discovery/registry."""
    info = {
        "name": "py-fsrs",
        "repo": "https://github.com/open-spaced-repetition/py-fsrs",
        "license": "MIT License",
        "package": "fsrs",
        "available": _PY_FSRS_AVAILABLE,
        "load_error": _PY_FSRS_IMPORT_ERROR,
        "capabilities": [
            "is_py_fsrs_available",
            "py_fsrs_memory_add",
            "py_fsrs_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_py_fsrs_available",
    "py_fsrs_memory_add",
    "py_fsrs_memory_search",
    "py_fsrs_get_info",
]

if _PY_FSRS_AVAILABLE:
    _logger.info("py-fsrs integration loaded")
else:
    _logger.debug("py-fsrs not available - no-op bridge")
