"""langkit integration for OKTIMAS.

langkit (Apache-2.0) [1467] — optional Python package bridge with OKTIMAS memory.
https://github.com/whylabs/langkit

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LANGKIT_AVAILABLE = False
_LANGKIT_IMPORT_ERROR = None
try:
    import langkit  # type: ignore
    _LANGKIT_AVAILABLE = True
    _LANGKIT_IMPORT_ERROR = None
except BaseException as exc:
    _LANGKIT_AVAILABLE = False
    _LANGKIT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.langkit")
_ENV_REQUIRED = ()


def is_langkit_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LANGKIT_AVAILABLE


def langkit_memory_add(text: str, namespace: str = "langkit") -> str:
    """Store a note in the OKTIMAS memory layer under the langkit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langkit_memory_search(query: str, namespace: str = "langkit", k: int = 3) -> list:
    """Search OKTIMAS memory for langkit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langkit_get_info() -> dict:
    """Return langkit integration info for discovery/registry."""
    info = {
        "name": "langkit",
        "repo": "https://github.com/whylabs/langkit",
        "license": "Apache-2.0",
        "package": "langkit",
        "available": _LANGKIT_AVAILABLE,
        "load_error": _LANGKIT_IMPORT_ERROR,
        "capabilities": [
            "is_langkit_available",
            "langkit_memory_add",
            "langkit_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_langkit_available",
    "langkit_memory_add",
    "langkit_memory_search",
    "langkit_get_info",
]

if _LANGKIT_AVAILABLE:
    _logger.info("langkit integration loaded")
else:
    _logger.debug("langkit not available - no-op bridge")
