"""mendableai/firecrawl integration for OKTIMAS.

mendableai/firecrawl (MIT License) [1223] — optional Python package bridge with OKTIMAS memory.
https://github.com/firecrawl/firecrawl

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FIRECRAWL_2_AVAILABLE = False
_FIRECRAWL_2_IMPORT_ERROR = None
try:
    import firecrawl  # type: ignore
    _FIRECRAWL_2_AVAILABLE = True
    _FIRECRAWL_2_IMPORT_ERROR = None
except BaseException as exc:
    _FIRECRAWL_2_AVAILABLE = False
    _FIRECRAWL_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.firecrawl_2")
_ENV_REQUIRED = ()


def is_firecrawl_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FIRECRAWL_2_AVAILABLE


def firecrawl_2_memory_add(text: str, namespace: str = "firecrawl_2") -> str:
    """Store a note in the OKTIMAS memory layer under the mendableai/firecrawl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firecrawl_2_memory_search(query: str, namespace: str = "firecrawl_2", k: int = 3) -> list:
    """Search OKTIMAS memory for mendableai/firecrawl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def firecrawl_2_get_info() -> dict:
    """Return mendableai/firecrawl integration info for discovery/registry."""
    info = {
        "name": "mendableai/firecrawl",
        "repo": "https://github.com/firecrawl/firecrawl",
        "license": "MIT License",
        "package": "firecrawl-py",
        "available": _FIRECRAWL_2_AVAILABLE,
        "load_error": _FIRECRAWL_2_IMPORT_ERROR,
        "capabilities": [
            "is_firecrawl_2_available",
            "firecrawl_2_memory_add",
            "firecrawl_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_firecrawl_2_available",
    "firecrawl_2_memory_add",
    "firecrawl_2_memory_search",
    "firecrawl_2_get_info",
]

if _FIRECRAWL_2_AVAILABLE:
    _logger.info("mendableai/firecrawl integration loaded")
else:
    _logger.debug("mendableai/firecrawl not available - no-op bridge")
