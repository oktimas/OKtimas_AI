"""benford-py integration for OKTIMAS.

benford-py (BSD 3-Clause) [1563] — optional Python package bridge with OKTIMAS memory.
https://github.com/milcent/benford_py

License: BSD 3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BENFORD_PY_AVAILABLE = False
_BENFORD_PY_IMPORT_ERROR = None
try:
    import benford_py  # type: ignore
    _BENFORD_PY_AVAILABLE = True
    _BENFORD_PY_IMPORT_ERROR = None
except BaseException as exc:
    _BENFORD_PY_AVAILABLE = False
    _BENFORD_PY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.benford_py")
_ENV_REQUIRED = ()


def is_benford_py_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BENFORD_PY_AVAILABLE


def benford_py_memory_add(text: str, namespace: str = "benford_py") -> str:
    """Store a note in the OKTIMAS memory layer under the benford-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def benford_py_memory_search(query: str, namespace: str = "benford_py", k: int = 3) -> list:
    """Search OKTIMAS memory for benford-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def benford_py_get_info() -> dict:
    """Return benford-py integration info for discovery/registry."""
    info = {
        "name": "benford-py",
        "repo": "https://github.com/milcent/benford_py",
        "license": "BSD 3-Clause",
        "package": "benford-py",
        "available": _BENFORD_PY_AVAILABLE,
        "load_error": _BENFORD_PY_IMPORT_ERROR,
        "capabilities": [
            "is_benford_py_available",
            "benford_py_memory_add",
            "benford_py_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_benford_py_available",
    "benford_py_memory_add",
    "benford_py_memory_search",
    "benford_py_get_info",
]

if _BENFORD_PY_AVAILABLE:
    _logger.info("benford-py integration loaded")
else:
    _logger.debug("benford-py not available - no-op bridge")
