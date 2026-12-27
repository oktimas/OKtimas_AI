"""LangServe integration for OKTIMAS.

LangServe (MIT) [B51] — optional Python package bridge with OKTIMAS memory.
https://github.com/langchain-ai/langserve

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LANGSERVE_AVAILABLE = False
_LANGSERVE_IMPORT_ERROR = None
try:
    import langserve  # type: ignore
    _LANGSERVE_AVAILABLE = True
    _LANGSERVE_IMPORT_ERROR = None
except Exception as exc:
    _LANGSERVE_AVAILABLE = False
    _LANGSERVE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.langserve")
_ENV_REQUIRED = ()


def is_langserve_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LANGSERVE_AVAILABLE


def langserve_memory_add(text: str, namespace: str = "langserve") -> str:
    """Store a note in the OKTIMAS memory layer under the LangServe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langserve_memory_search(query: str, namespace: str = "langserve", k: int = 3) -> list:
    """Search OKTIMAS memory for LangServe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langserve_get_info() -> dict:
    """Return LangServe integration info for discovery/registry."""
    info = {
        "name": "LangServe",
        "repo": "https://github.com/langchain-ai/langserve",
        "license": "MIT",
        "package": "langserve",
        "available": _LANGSERVE_AVAILABLE,
        "load_error": _LANGSERVE_IMPORT_ERROR,
        "capabilities": [
            "is_langserve_available",
            "langserve_memory_add",
            "langserve_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_langserve_available",
    "langserve_memory_add",
    "langserve_memory_search",
    "langserve_get_info",
]

if _LANGSERVE_AVAILABLE:
    _logger.info("LangServe integration loaded")
else:
    _logger.debug("LangServe not available - no-op bridge")
