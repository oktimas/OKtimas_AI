"""BambooAI integration for OKTIMAS.

BambooAI (MIT) [61] — optional Python package bridge with OKTIMAS memory.
https://github.com/pgalko/BambooAI

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BAMBOOAI_AVAILABLE = False
_BAMBOOAI_IMPORT_ERROR = None
try:
    import bambooai  # type: ignore
    _BAMBOOAI_AVAILABLE = True
    _BAMBOOAI_IMPORT_ERROR = None
except BaseException as exc:
    _BAMBOOAI_AVAILABLE = False
    _BAMBOOAI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.bambooai")
_ENV_REQUIRED = ('BAMBOOAI_URL',)


def is_bambooai_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BAMBOOAI_AVAILABLE


def bambooai_memory_add(text: str, namespace: str = "bambooai") -> str:
    """Store a note in the OKTIMAS memory layer under the BambooAI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bambooai_memory_search(query: str, namespace: str = "bambooai", k: int = 3) -> list:
    """Search OKTIMAS memory for BambooAI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bambooai_get_info() -> dict:
    """Return BambooAI integration info for discovery/registry."""
    info = {
        "name": "BambooAI",
        "repo": "https://github.com/pgalko/BambooAI",
        "license": "MIT",
        "package": "bambooai",
        "available": _BAMBOOAI_AVAILABLE,
        "load_error": _BAMBOOAI_IMPORT_ERROR,
        "capabilities": [
            "is_bambooai_available",
            "bambooai_memory_add",
            "bambooai_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_bambooai_available",
    "bambooai_memory_add",
    "bambooai_memory_search",
    "bambooai_get_info",
]

if _BAMBOOAI_AVAILABLE:
    _logger.info("BambooAI integration loaded")
else:
    _logger.debug("BambooAI not available - no-op bridge")
