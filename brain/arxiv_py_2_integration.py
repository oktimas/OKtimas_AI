"""arxiv.py integration for OKTIMAS.

arxiv.py (MIT License) [1425] — optional Python package bridge with OKTIMAS memory.
https://github.com/lukasschwab/arxiv.py

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ARXIV_PY_2_AVAILABLE = False
_ARXIV_PY_2_IMPORT_ERROR = None
try:
    import arxiv  # type: ignore
    _ARXIV_PY_2_AVAILABLE = True
    _ARXIV_PY_2_IMPORT_ERROR = None
except BaseException as exc:
    _ARXIV_PY_2_AVAILABLE = False
    _ARXIV_PY_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.arxiv_py_2")
_ENV_REQUIRED = ()


def is_arxiv_py_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ARXIV_PY_2_AVAILABLE


def arxiv_py_2_memory_add(text: str, namespace: str = "arxiv_py_2") -> str:
    """Store a note in the OKTIMAS memory layer under the arxiv.py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def arxiv_py_2_memory_search(query: str, namespace: str = "arxiv_py_2", k: int = 3) -> list:
    """Search OKTIMAS memory for arxiv.py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def arxiv_py_2_get_info() -> dict:
    """Return arxiv.py integration info for discovery/registry."""
    info = {
        "name": "arxiv.py",
        "repo": "https://github.com/lukasschwab/arxiv.py",
        "license": "MIT License",
        "package": "arxiv",
        "available": _ARXIV_PY_2_AVAILABLE,
        "load_error": _ARXIV_PY_2_IMPORT_ERROR,
        "capabilities": [
            "is_arxiv_py_2_available",
            "arxiv_py_2_memory_add",
            "arxiv_py_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_arxiv_py_2_available",
    "arxiv_py_2_memory_add",
    "arxiv_py_2_memory_search",
    "arxiv_py_2_get_info",
]

if _ARXIV_PY_2_AVAILABLE:
    _logger.info("arxiv.py integration loaded")
else:
    _logger.debug("arxiv.py not available - no-op bridge")
