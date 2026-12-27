"""Langroid integration for OKTIMAS.

Langroid (MIT) [B20] — optional Python package bridge with OKTIMAS memory.
https://github.com/langroid/langroid

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LANGROID_AVAILABLE = False
_LANGROID_IMPORT_ERROR = None
try:
    import langroid  # type: ignore
    _LANGROID_AVAILABLE = True
    _LANGROID_IMPORT_ERROR = None
except Exception as exc:
    _LANGROID_AVAILABLE = False
    _LANGROID_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.langroid")
_ENV_REQUIRED = ()


def is_langroid_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LANGROID_AVAILABLE


def langroid_memory_add(text: str, namespace: str = "langroid") -> str:
    """Store a note in the OKTIMAS memory layer under the Langroid namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langroid_memory_search(query: str, namespace: str = "langroid", k: int = 3) -> list:
    """Search OKTIMAS memory for Langroid notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langroid_get_info() -> dict:
    """Return Langroid integration info for discovery/registry."""
    info = {
        "name": "Langroid",
        "repo": "https://github.com/langroid/langroid",
        "license": "MIT",
        "package": "langroid",
        "available": _LANGROID_AVAILABLE,
        "load_error": _LANGROID_IMPORT_ERROR,
        "capabilities": [
            "is_langroid_available",
            "langroid_memory_add",
            "langroid_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_langroid_available",
    "langroid_memory_add",
    "langroid_memory_search",
    "langroid_get_info",
]

if _LANGROID_AVAILABLE:
    _logger.info("Langroid integration loaded")
else:
    _logger.debug("Langroid not available - no-op bridge")
