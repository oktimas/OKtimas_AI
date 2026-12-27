"""camel_tools integration for OKTIMAS.

camel_tools (MIT) [1409] — optional Python package bridge with OKTIMAS memory.
https://github.com/CAMeL-Lab/camel_tools

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CAMEL_TOOLS_AVAILABLE = False
_CAMEL_TOOLS_IMPORT_ERROR = None
try:
    import camel_tools  # type: ignore
    _CAMEL_TOOLS_AVAILABLE = True
    _CAMEL_TOOLS_IMPORT_ERROR = None
except BaseException as exc:
    _CAMEL_TOOLS_AVAILABLE = False
    _CAMEL_TOOLS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.camel_tools")
_ENV_REQUIRED = ()


def is_camel_tools_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CAMEL_TOOLS_AVAILABLE


def camel_tools_memory_add(text: str, namespace: str = "camel_tools") -> str:
    """Store a note in the OKTIMAS memory layer under the camel_tools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def camel_tools_memory_search(query: str, namespace: str = "camel_tools", k: int = 3) -> list:
    """Search OKTIMAS memory for camel_tools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def camel_tools_get_info() -> dict:
    """Return camel_tools integration info for discovery/registry."""
    info = {
        "name": "camel_tools",
        "repo": "https://github.com/CAMeL-Lab/camel_tools",
        "license": "MIT",
        "package": "camel-tools",
        "available": _CAMEL_TOOLS_AVAILABLE,
        "load_error": _CAMEL_TOOLS_IMPORT_ERROR,
        "capabilities": [
            "is_camel_tools_available",
            "camel_tools_memory_add",
            "camel_tools_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_camel_tools_available",
    "camel_tools_memory_add",
    "camel_tools_memory_search",
    "camel_tools_get_info",
]

if _CAMEL_TOOLS_AVAILABLE:
    _logger.info("camel_tools integration loaded")
else:
    _logger.debug("camel_tools not available - no-op bridge")
