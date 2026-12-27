"""BAML integration for OKTIMAS.

BAML (Apache-2.0) [B42] — optional Python package bridge with OKTIMAS memory.
https://github.com/BoundaryML/baml

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BAML_AVAILABLE = False
_BAML_IMPORT_ERROR = None
try:
    import baml  # type: ignore
    _BAML_AVAILABLE = True
    _BAML_IMPORT_ERROR = None
except Exception as exc:
    _BAML_AVAILABLE = False
    _BAML_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.baml")
_ENV_REQUIRED = ()


def is_baml_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BAML_AVAILABLE


def baml_memory_add(text: str, namespace: str = "baml") -> str:
    """Store a note in the OKTIMAS memory layer under the BAML namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def baml_memory_search(query: str, namespace: str = "baml", k: int = 3) -> list:
    """Search OKTIMAS memory for BAML notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def baml_get_info() -> dict:
    """Return BAML integration info for discovery/registry."""
    info = {
        "name": "BAML",
        "repo": "https://github.com/BoundaryML/baml",
        "license": "Apache-2.0",
        "package": "baml-py",
        "available": _BAML_AVAILABLE,
        "load_error": _BAML_IMPORT_ERROR,
        "capabilities": [
            "is_baml_available",
            "baml_memory_add",
            "baml_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_baml_available",
    "baml_memory_add",
    "baml_memory_search",
    "baml_get_info",
]

if _BAML_AVAILABLE:
    _logger.info("BAML integration loaded")
else:
    _logger.debug("BAML not available - no-op bridge")
