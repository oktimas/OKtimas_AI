"""doctr integration for OKTIMAS.

doctr (unverified) [1535] — optional Python package bridge with OKTIMAS memory.
https://github.com/mindee/doctr

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DOCTR_2_AVAILABLE = False
_DOCTR_2_IMPORT_ERROR = None
try:
    import doctr  # type: ignore
    _DOCTR_2_AVAILABLE = True
    _DOCTR_2_IMPORT_ERROR = None
except BaseException as exc:
    _DOCTR_2_AVAILABLE = False
    _DOCTR_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.doctr_2")
_ENV_REQUIRED = ()


def is_doctr_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DOCTR_2_AVAILABLE


def doctr_2_memory_add(text: str, namespace: str = "doctr_2") -> str:
    """Store a note in the OKTIMAS memory layer under the doctr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def doctr_2_memory_search(query: str, namespace: str = "doctr_2", k: int = 3) -> list:
    """Search OKTIMAS memory for doctr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def doctr_2_get_info() -> dict:
    """Return doctr integration info for discovery/registry."""
    info = {
        "name": "doctr",
        "repo": "https://github.com/mindee/doctr",
        "license": "unverified",
        "package": "python-doctr",
        "available": _DOCTR_2_AVAILABLE,
        "load_error": _DOCTR_2_IMPORT_ERROR,
        "capabilities": [
            "is_doctr_2_available",
            "doctr_2_memory_add",
            "doctr_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_doctr_2_available",
    "doctr_2_memory_add",
    "doctr_2_memory_search",
    "doctr_2_get_info",
]

if _DOCTR_2_AVAILABLE:
    _logger.info("doctr integration loaded")
else:
    _logger.debug("doctr not available - no-op bridge")
