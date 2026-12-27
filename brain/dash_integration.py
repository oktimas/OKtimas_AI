"""Dash integration for OKTIMAS.

Dash (MIT) [B307] — optional Python package bridge with OKTIMAS memory.
https://github.com/plotly/dash

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DASH_AVAILABLE = False
_DASH_IMPORT_ERROR = None
try:
    import dash  # type: ignore
    _DASH_AVAILABLE = True
    _DASH_IMPORT_ERROR = None
except Exception as exc:
    _DASH_AVAILABLE = False
    _DASH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dash")
_ENV_REQUIRED = ()


def is_dash_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DASH_AVAILABLE


def dash_memory_add(text: str, namespace: str = "dash") -> str:
    """Store a note in the OKTIMAS memory layer under the Dash namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dash_memory_search(query: str, namespace: str = "dash", k: int = 3) -> list:
    """Search OKTIMAS memory for Dash notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dash_get_info() -> dict:
    """Return Dash integration info for discovery/registry."""
    info = {
        "name": "Dash",
        "repo": "https://github.com/plotly/dash",
        "license": "MIT",
        "package": "dash",
        "available": _DASH_AVAILABLE,
        "load_error": _DASH_IMPORT_ERROR,
        "capabilities": [
            "is_dash_available",
            "dash_memory_add",
            "dash_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dash_available",
    "dash_memory_add",
    "dash_memory_search",
    "dash_get_info",
]

if _DASH_AVAILABLE:
    _logger.info("Dash integration loaded")
else:
    _logger.debug("Dash not available - no-op bridge")
