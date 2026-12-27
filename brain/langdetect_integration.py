"""Mimino666/langdetect integration for OKTIMAS.

Mimino666/langdetect (MIT) [1104] — optional Python package bridge with OKTIMAS memory.
https://github.com/Mimino666/langdetect

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LANGDETECT_AVAILABLE = False
_LANGDETECT_IMPORT_ERROR = None
try:
    import langdetect  # type: ignore
    _LANGDETECT_AVAILABLE = True
    _LANGDETECT_IMPORT_ERROR = None
except BaseException as exc:
    _LANGDETECT_AVAILABLE = False
    _LANGDETECT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.langdetect")
_ENV_REQUIRED = ()


def is_langdetect_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LANGDETECT_AVAILABLE


def langdetect_memory_add(text: str, namespace: str = "langdetect") -> str:
    """Store a note in the OKTIMAS memory layer under the Mimino666/langdetect namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langdetect_memory_search(query: str, namespace: str = "langdetect", k: int = 3) -> list:
    """Search OKTIMAS memory for Mimino666/langdetect notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langdetect_get_info() -> dict:
    """Return Mimino666/langdetect integration info for discovery/registry."""
    info = {
        "name": "Mimino666/langdetect",
        "repo": "https://github.com/Mimino666/langdetect",
        "license": "MIT",
        "package": "langdetect",
        "available": _LANGDETECT_AVAILABLE,
        "load_error": _LANGDETECT_IMPORT_ERROR,
        "capabilities": [
            "is_langdetect_available",
            "langdetect_memory_add",
            "langdetect_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_langdetect_available",
    "langdetect_memory_add",
    "langdetect_memory_search",
    "langdetect_get_info",
]

if _LANGDETECT_AVAILABLE:
    _logger.info("Mimino666/langdetect integration loaded")
else:
    _logger.debug("Mimino666/langdetect not available - no-op bridge")
