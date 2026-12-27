"""docstrange integration for OKTIMAS.

docstrange (MIT) [137] — optional Python package bridge with OKTIMAS memory.
https://github.com/NanoNets/docstrange

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DOCSTRANGE_AVAILABLE = False
_DOCSTRANGE_IMPORT_ERROR = None
try:
    import docstrange  # type: ignore
    _DOCSTRANGE_AVAILABLE = True
    _DOCSTRANGE_IMPORT_ERROR = None
except BaseException as exc:
    _DOCSTRANGE_AVAILABLE = False
    _DOCSTRANGE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.docstrange")
_ENV_REQUIRED = ('DOCSTRANGE_URL',)


def is_docstrange_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DOCSTRANGE_AVAILABLE


def docstrange_memory_add(text: str, namespace: str = "docstrange") -> str:
    """Store a note in the OKTIMAS memory layer under the docstrange namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def docstrange_memory_search(query: str, namespace: str = "docstrange", k: int = 3) -> list:
    """Search OKTIMAS memory for docstrange notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def docstrange_get_info() -> dict:
    """Return docstrange integration info for discovery/registry."""
    info = {
        "name": "docstrange",
        "repo": "https://github.com/NanoNets/docstrange",
        "license": "MIT",
        "package": "docstrange",
        "available": _DOCSTRANGE_AVAILABLE,
        "load_error": _DOCSTRANGE_IMPORT_ERROR,
        "capabilities": [
            "is_docstrange_available",
            "docstrange_memory_add",
            "docstrange_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_docstrange_available",
    "docstrange_memory_add",
    "docstrange_memory_search",
    "docstrange_get_info",
]

if _DOCSTRANGE_AVAILABLE:
    _logger.info("docstrange integration loaded")
else:
    _logger.debug("docstrange not available - no-op bridge")
