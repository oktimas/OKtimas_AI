"""docTR integration for OKTIMAS.

Document text recognition pipeline.
https://github.com/mindee/doctr

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DOCTR_AVAILABLE = False
_DOCTR_IMPORT_ERROR = None
try:
    import doctr  # type: ignore
    _DOCTR_AVAILABLE = True
    _DOCTR_IMPORT_ERROR = None
except Exception as exc:
    _DOCTR_AVAILABLE = False
    _DOCTR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.doctr")
_ENV_REQUIRED = ()


def is_doctr_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DOCTR_AVAILABLE


def doctr_memory_add(text: str, namespace: str = "doctr") -> str:
    """Store a note in the OKTIMAS memory layer under the docTR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def doctr_memory_search(query: str, namespace: str = "doctr", k: int = 3) -> list:
    """Search OKTIMAS memory for docTR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def doctr_get_info() -> dict:
    """Return docTR integration info for discovery/registry."""
    info = {
        "name": "docTR",
        "repo": "https://github.com/mindee/doctr",
        "license": "Apache-2.0",
        "package": "python-doctr",
        "available": _DOCTR_AVAILABLE,
        "load_error": _DOCTR_IMPORT_ERROR,
        "capabilities": [
            "is_doctr_available",
            "doctr_memory_add",
            "doctr_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_doctr_available",
    "doctr_memory_add",
    "doctr_memory_search",
    "doctr_get_info",
]

if _DOCTR_AVAILABLE:
    _logger.info("docTR integration loaded")
else:
    _logger.debug("docTR not available - no-op bridge")
