"""Presidio integration for OKTIMAS.

Presidio (MIT License) [1190] — optional Python package bridge with OKTIMAS memory.
https://github.com/data-privacy-stack/presidio

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PRESIDIO_AVAILABLE = False
_PRESIDIO_IMPORT_ERROR = None
try:
    import presidio_analyzer  # type: ignore
    _PRESIDIO_AVAILABLE = True
    _PRESIDIO_IMPORT_ERROR = None
except BaseException as exc:
    _PRESIDIO_AVAILABLE = False
    _PRESIDIO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.presidio")
_ENV_REQUIRED = ()


def is_presidio_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PRESIDIO_AVAILABLE


def presidio_memory_add(text: str, namespace: str = "presidio") -> str:
    """Store a note in the OKTIMAS memory layer under the Presidio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def presidio_memory_search(query: str, namespace: str = "presidio", k: int = 3) -> list:
    """Search OKTIMAS memory for Presidio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def presidio_get_info() -> dict:
    """Return Presidio integration info for discovery/registry."""
    info = {
        "name": "Presidio",
        "repo": "https://github.com/data-privacy-stack/presidio",
        "license": "MIT License",
        "package": "presidio-analyzer",
        "available": _PRESIDIO_AVAILABLE,
        "load_error": _PRESIDIO_IMPORT_ERROR,
        "capabilities": [
            "is_presidio_available",
            "presidio_memory_add",
            "presidio_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_presidio_available",
    "presidio_memory_add",
    "presidio_memory_search",
    "presidio_get_info",
]

if _PRESIDIO_AVAILABLE:
    _logger.info("Presidio integration loaded")
else:
    _logger.debug("Presidio not available - no-op bridge")
