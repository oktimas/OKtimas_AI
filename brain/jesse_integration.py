"""Jesse integration for OKTIMAS.

Jesse (MIT License) [589] — optional Python package bridge with OKTIMAS memory.
https://github.com/jesse-ai/jesse

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_JESSE_AVAILABLE = False
_JESSE_IMPORT_ERROR = None
try:
    import jesse  # type: ignore
    _JESSE_AVAILABLE = True
    _JESSE_IMPORT_ERROR = None
except BaseException as exc:
    _JESSE_AVAILABLE = False
    _JESSE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.jesse")
_ENV_REQUIRED = ()


def is_jesse_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _JESSE_AVAILABLE


def jesse_memory_add(text: str, namespace: str = "jesse") -> str:
    """Store a note in the OKTIMAS memory layer under the Jesse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jesse_memory_search(query: str, namespace: str = "jesse", k: int = 3) -> list:
    """Search OKTIMAS memory for Jesse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jesse_get_info() -> dict:
    """Return Jesse integration info for discovery/registry."""
    info = {
        "name": "Jesse",
        "repo": "https://github.com/jesse-ai/jesse",
        "license": "MIT License",
        "package": "jesse",
        "available": _JESSE_AVAILABLE,
        "load_error": _JESSE_IMPORT_ERROR,
        "capabilities": [
            "is_jesse_available",
            "jesse_memory_add",
            "jesse_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_jesse_available",
    "jesse_memory_add",
    "jesse_memory_search",
    "jesse_get_info",
]

if _JESSE_AVAILABLE:
    _logger.info("Jesse integration loaded")
else:
    _logger.debug("Jesse not available - no-op bridge")
