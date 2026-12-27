"""Mirascope integration for OKTIMAS.

Mirascope (MIT) [B43] — optional Python package bridge with OKTIMAS memory.
https://github.com/Mirascope/mirascope

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MIRASCOPE_AVAILABLE = False
_MIRASCOPE_IMPORT_ERROR = None
try:
    import mirascope  # type: ignore
    _MIRASCOPE_AVAILABLE = True
    _MIRASCOPE_IMPORT_ERROR = None
except Exception as exc:
    _MIRASCOPE_AVAILABLE = False
    _MIRASCOPE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mirascope")
_ENV_REQUIRED = ()


def is_mirascope_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MIRASCOPE_AVAILABLE


def mirascope_memory_add(text: str, namespace: str = "mirascope") -> str:
    """Store a note in the OKTIMAS memory layer under the Mirascope namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mirascope_memory_search(query: str, namespace: str = "mirascope", k: int = 3) -> list:
    """Search OKTIMAS memory for Mirascope notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mirascope_get_info() -> dict:
    """Return Mirascope integration info for discovery/registry."""
    info = {
        "name": "Mirascope",
        "repo": "https://github.com/Mirascope/mirascope",
        "license": "MIT",
        "package": "mirascope",
        "available": _MIRASCOPE_AVAILABLE,
        "load_error": _MIRASCOPE_IMPORT_ERROR,
        "capabilities": [
            "is_mirascope_available",
            "mirascope_memory_add",
            "mirascope_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mirascope_available",
    "mirascope_memory_add",
    "mirascope_memory_search",
    "mirascope_get_info",
]

if _MIRASCOPE_AVAILABLE:
    _logger.info("Mirascope integration loaded")
else:
    _logger.debug("Mirascope not available - no-op bridge")
