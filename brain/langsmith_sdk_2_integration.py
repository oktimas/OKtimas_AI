"""langsmith-sdk integration for OKTIMAS.

langsmith-sdk (MIT License) [1481] — optional Python package bridge with OKTIMAS memory.
https://github.com/langchain-ai/langsmith-sdk

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LANGSMITH_SDK_2_AVAILABLE = False
_LANGSMITH_SDK_2_IMPORT_ERROR = None
try:
    import langsmith  # type: ignore
    _LANGSMITH_SDK_2_AVAILABLE = True
    _LANGSMITH_SDK_2_IMPORT_ERROR = None
except BaseException as exc:
    _LANGSMITH_SDK_2_AVAILABLE = False
    _LANGSMITH_SDK_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.langsmith_sdk_2")
_ENV_REQUIRED = ()


def is_langsmith_sdk_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LANGSMITH_SDK_2_AVAILABLE


def langsmith_sdk_2_memory_add(text: str, namespace: str = "langsmith_sdk_2") -> str:
    """Store a note in the OKTIMAS memory layer under the langsmith-sdk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langsmith_sdk_2_memory_search(query: str, namespace: str = "langsmith_sdk_2", k: int = 3) -> list:
    """Search OKTIMAS memory for langsmith-sdk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langsmith_sdk_2_get_info() -> dict:
    """Return langsmith-sdk integration info for discovery/registry."""
    info = {
        "name": "langsmith-sdk",
        "repo": "https://github.com/langchain-ai/langsmith-sdk",
        "license": "MIT License",
        "package": "langsmith",
        "available": _LANGSMITH_SDK_2_AVAILABLE,
        "load_error": _LANGSMITH_SDK_2_IMPORT_ERROR,
        "capabilities": [
            "is_langsmith_sdk_2_available",
            "langsmith_sdk_2_memory_add",
            "langsmith_sdk_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_langsmith_sdk_2_available",
    "langsmith_sdk_2_memory_add",
    "langsmith_sdk_2_memory_search",
    "langsmith_sdk_2_get_info",
]

if _LANGSMITH_SDK_2_AVAILABLE:
    _logger.info("langsmith-sdk integration loaded")
else:
    _logger.debug("langsmith-sdk not available - no-op bridge")
