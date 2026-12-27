"""Chronos integration for OKTIMAS.

Pretrained time-series foundation models.
https://github.com/amazon-science/chronos-forecasting

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CHRONOS_AVAILABLE = False
_CHRONOS_IMPORT_ERROR = None
try:
    import chronos  # type: ignore
    _CHRONOS_AVAILABLE = True
    _CHRONOS_IMPORT_ERROR = None
except Exception as exc:
    _CHRONOS_AVAILABLE = False
    _CHRONOS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.chronos")
_ENV_REQUIRED = ()


def is_chronos_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CHRONOS_AVAILABLE


def chronos_memory_add(text: str, namespace: str = "chronos") -> str:
    """Store a note in the OKTIMAS memory layer under the Chronos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chronos_memory_search(query: str, namespace: str = "chronos", k: int = 3) -> list:
    """Search OKTIMAS memory for Chronos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chronos_get_info() -> dict:
    """Return Chronos integration info for discovery/registry."""
    info = {
        "name": "Chronos",
        "repo": "https://github.com/amazon-science/chronos-forecasting",
        "license": "Apache-2.0",
        "package": "chronos-forecasting",
        "available": _CHRONOS_AVAILABLE,
        "load_error": _CHRONOS_IMPORT_ERROR,
        "capabilities": [
            "is_chronos_available",
            "chronos_memory_add",
            "chronos_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_chronos_available",
    "chronos_memory_add",
    "chronos_memory_search",
    "chronos_get_info",
]

if _CHRONOS_AVAILABLE:
    _logger.info("Chronos integration loaded")
else:
    _logger.debug("Chronos not available - no-op bridge")
