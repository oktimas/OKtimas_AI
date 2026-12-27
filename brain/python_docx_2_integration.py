"""python-openxml/python-docx integration for OKTIMAS.

python-openxml/python-docx (MIT) [1121] — optional Python package bridge with OKTIMAS memory.
https://github.com/python-openxml/python-docx

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYTHON_DOCX_2_AVAILABLE = False
_PYTHON_DOCX_2_IMPORT_ERROR = None
try:
    import docx  # type: ignore
    _PYTHON_DOCX_2_AVAILABLE = True
    _PYTHON_DOCX_2_IMPORT_ERROR = None
except BaseException as exc:
    _PYTHON_DOCX_2_AVAILABLE = False
    _PYTHON_DOCX_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.python_docx_2")
_ENV_REQUIRED = ()


def is_python_docx_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYTHON_DOCX_2_AVAILABLE


def python_docx_2_memory_add(text: str, namespace: str = "python_docx_2") -> str:
    """Store a note in the OKTIMAS memory layer under the python-openxml/python-docx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def python_docx_2_memory_search(query: str, namespace: str = "python_docx_2", k: int = 3) -> list:
    """Search OKTIMAS memory for python-openxml/python-docx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def python_docx_2_get_info() -> dict:
    """Return python-openxml/python-docx integration info for discovery/registry."""
    info = {
        "name": "python-openxml/python-docx",
        "repo": "https://github.com/python-openxml/python-docx",
        "license": "MIT",
        "package": "python-docx",
        "available": _PYTHON_DOCX_2_AVAILABLE,
        "load_error": _PYTHON_DOCX_2_IMPORT_ERROR,
        "capabilities": [
            "is_python_docx_2_available",
            "python_docx_2_memory_add",
            "python_docx_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_python_docx_2_available",
    "python_docx_2_memory_add",
    "python_docx_2_memory_search",
    "python_docx_2_get_info",
]

if _PYTHON_DOCX_2_AVAILABLE:
    _logger.info("python-openxml/python-docx integration loaded")
else:
    _logger.debug("python-openxml/python-docx not available - no-op bridge")
