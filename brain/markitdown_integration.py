"""microsoft/markitdown integration for OKTIMAS.

microsoft/markitdown (unverified) [1117] — optional Python package bridge with OKTIMAS memory.
https://github.com/microsoft/markitdown

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MARKITDOWN_AVAILABLE = False
_MARKITDOWN_IMPORT_ERROR = None
try:
    import markitdown  # type: ignore
    _MARKITDOWN_AVAILABLE = True
    _MARKITDOWN_IMPORT_ERROR = None
except BaseException as exc:
    _MARKITDOWN_AVAILABLE = False
    _MARKITDOWN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.markitdown")
_ENV_REQUIRED = ()


def is_markitdown_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MARKITDOWN_AVAILABLE


def markitdown_memory_add(text: str, namespace: str = "markitdown") -> str:
    """Store a note in the OKTIMAS memory layer under the microsoft/markitdown namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def markitdown_memory_search(query: str, namespace: str = "markitdown", k: int = 3) -> list:
    """Search OKTIMAS memory for microsoft/markitdown notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def markitdown_get_info() -> dict:
    """Return microsoft/markitdown integration info for discovery/registry."""
    info = {
        "name": "microsoft/markitdown",
        "repo": "https://github.com/microsoft/markitdown",
        "license": "unverified",
        "package": "markitdown",
        "available": _MARKITDOWN_AVAILABLE,
        "load_error": _MARKITDOWN_IMPORT_ERROR,
        "capabilities": [
            "is_markitdown_available",
            "markitdown_memory_add",
            "markitdown_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_markitdown_available",
    "markitdown_memory_add",
    "markitdown_memory_search",
    "markitdown_get_info",
]

if _MARKITDOWN_AVAILABLE:
    _logger.info("microsoft/markitdown integration loaded")
else:
    _logger.debug("microsoft/markitdown not available - no-op bridge")
