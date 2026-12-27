"""ToolUniverse integration for OKTIMAS.

ToolUniverse (Apache-2.0) [129] — optional Python package bridge with OKTIMAS memory.
https://github.com/mims-harvard/ToolUniverse

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TOOLUNIVERSE_AVAILABLE = False
_TOOLUNIVERSE_IMPORT_ERROR = None
try:
    import tooluniverse  # type: ignore
    _TOOLUNIVERSE_AVAILABLE = True
    _TOOLUNIVERSE_IMPORT_ERROR = None
except BaseException as exc:
    _TOOLUNIVERSE_AVAILABLE = False
    _TOOLUNIVERSE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tooluniverse")
_ENV_REQUIRED = ('TOOLUNIVERSE_URL',)


def is_tooluniverse_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TOOLUNIVERSE_AVAILABLE


def tooluniverse_memory_add(text: str, namespace: str = "tooluniverse") -> str:
    """Store a note in the OKTIMAS memory layer under the ToolUniverse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tooluniverse_memory_search(query: str, namespace: str = "tooluniverse", k: int = 3) -> list:
    """Search OKTIMAS memory for ToolUniverse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tooluniverse_get_info() -> dict:
    """Return ToolUniverse integration info for discovery/registry."""
    info = {
        "name": "ToolUniverse",
        "repo": "https://github.com/mims-harvard/ToolUniverse",
        "license": "Apache-2.0",
        "package": "tooluniverse",
        "available": _TOOLUNIVERSE_AVAILABLE,
        "load_error": _TOOLUNIVERSE_IMPORT_ERROR,
        "capabilities": [
            "is_tooluniverse_available",
            "tooluniverse_memory_add",
            "tooluniverse_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tooluniverse_available",
    "tooluniverse_memory_add",
    "tooluniverse_memory_search",
    "tooluniverse_get_info",
]

if _TOOLUNIVERSE_AVAILABLE:
    _logger.info("ToolUniverse integration loaded")
else:
    _logger.debug("ToolUniverse not available - no-op bridge")
