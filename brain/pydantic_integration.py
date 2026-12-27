"""Pydantic integration for OKTIMAS.

Pydantic (MIT) [328] — optional Python package bridge with OKTIMAS memory.
https://github.com/pydantic/pydantic

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYDANTIC_AVAILABLE = False
_PYDANTIC_IMPORT_ERROR = None
try:
    import pydantic  # type: ignore
    _PYDANTIC_AVAILABLE = True
    _PYDANTIC_IMPORT_ERROR = None
except Exception as exc:
    _PYDANTIC_AVAILABLE = False
    _PYDANTIC_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pydantic")
_ENV_REQUIRED = ()


def is_pydantic_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYDANTIC_AVAILABLE


def pydantic_memory_add(text: str, namespace: str = "pydantic") -> str:
    """Store a note in the OKTIMAS memory layer under the Pydantic namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pydantic_memory_search(query: str, namespace: str = "pydantic", k: int = 3) -> list:
    """Search OKTIMAS memory for Pydantic notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pydantic_get_info() -> dict:
    """Return Pydantic integration info for discovery/registry."""
    info = {
        "name": "Pydantic",
        "repo": "https://github.com/pydantic/pydantic",
        "license": "MIT",
        "package": "pydantic",
        "available": _PYDANTIC_AVAILABLE,
        "load_error": _PYDANTIC_IMPORT_ERROR,
        "capabilities": [
            "is_pydantic_available",
            "pydantic_memory_add",
            "pydantic_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pydantic_available",
    "pydantic_memory_add",
    "pydantic_memory_search",
    "pydantic_get_info",
]

if _PYDANTIC_AVAILABLE:
    _logger.info("Pydantic integration loaded")
else:
    _logger.debug("Pydantic not available - no-op bridge")
