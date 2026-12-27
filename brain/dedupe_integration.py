"""dedupe integration for OKTIMAS.

dedupe (MIT License) [1605] — optional Python package bridge with OKTIMAS memory.
https://github.com/dedupeio/dedupe

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DEDUPE_AVAILABLE = False
_DEDUPE_IMPORT_ERROR = None
try:
    import dedupe  # type: ignore
    _DEDUPE_AVAILABLE = True
    _DEDUPE_IMPORT_ERROR = None
except BaseException as exc:
    _DEDUPE_AVAILABLE = False
    _DEDUPE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dedupe")
_ENV_REQUIRED = ()


def is_dedupe_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DEDUPE_AVAILABLE


def dedupe_memory_add(text: str, namespace: str = "dedupe") -> str:
    """Store a note in the OKTIMAS memory layer under the dedupe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dedupe_memory_search(query: str, namespace: str = "dedupe", k: int = 3) -> list:
    """Search OKTIMAS memory for dedupe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dedupe_get_info() -> dict:
    """Return dedupe integration info for discovery/registry."""
    info = {
        "name": "dedupe",
        "repo": "https://github.com/dedupeio/dedupe",
        "license": "MIT License",
        "package": "dedupe",
        "available": _DEDUPE_AVAILABLE,
        "load_error": _DEDUPE_IMPORT_ERROR,
        "capabilities": [
            "is_dedupe_available",
            "dedupe_memory_add",
            "dedupe_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dedupe_available",
    "dedupe_memory_add",
    "dedupe_memory_search",
    "dedupe_get_info",
]

if _DEDUPE_AVAILABLE:
    _logger.info("dedupe integration loaded")
else:
    _logger.debug("dedupe not available - no-op bridge")
