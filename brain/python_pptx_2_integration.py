"""python-pptx integration for OKTIMAS.

python-pptx (MIT) [1334] — optional Python package bridge with OKTIMAS memory.
https://github.com/scanny/python-pptx

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYTHON_PPTX_2_AVAILABLE = False
_PYTHON_PPTX_2_IMPORT_ERROR = None
try:
    import python_pptx  # type: ignore
    _PYTHON_PPTX_2_AVAILABLE = True
    _PYTHON_PPTX_2_IMPORT_ERROR = None
except BaseException as exc:
    _PYTHON_PPTX_2_AVAILABLE = False
    _PYTHON_PPTX_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.python_pptx_2")
_ENV_REQUIRED = ()


def is_python_pptx_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYTHON_PPTX_2_AVAILABLE


def python_pptx_2_memory_add(text: str, namespace: str = "python_pptx_2") -> str:
    """Store a note in the OKTIMAS memory layer under the python-pptx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def python_pptx_2_memory_search(query: str, namespace: str = "python_pptx_2", k: int = 3) -> list:
    """Search OKTIMAS memory for python-pptx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def python_pptx_2_get_info() -> dict:
    """Return python-pptx integration info for discovery/registry."""
    info = {
        "name": "python-pptx",
        "repo": "https://github.com/scanny/python-pptx",
        "license": "MIT",
        "package": "python-pptx",
        "available": _PYTHON_PPTX_2_AVAILABLE,
        "load_error": _PYTHON_PPTX_2_IMPORT_ERROR,
        "capabilities": [
            "is_python_pptx_2_available",
            "python_pptx_2_memory_add",
            "python_pptx_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_python_pptx_2_available",
    "python_pptx_2_memory_add",
    "python_pptx_2_memory_search",
    "python_pptx_2_get_info",
]

if _PYTHON_PPTX_2_AVAILABLE:
    _logger.info("python-pptx integration loaded")
else:
    _logger.debug("python-pptx not available - no-op bridge")
