"""Prophet integration for OKTIMAS.

Prophet (MIT) [1163] — optional Python package bridge with OKTIMAS memory.
https://github.com/meta/prophet

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PROPHET_2_AVAILABLE = False
_PROPHET_2_IMPORT_ERROR = None
try:
    import prophet  # type: ignore
    _PROPHET_2_AVAILABLE = True
    _PROPHET_2_IMPORT_ERROR = None
except BaseException as exc:
    _PROPHET_2_AVAILABLE = False
    _PROPHET_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.prophet_2")
_ENV_REQUIRED = ()


def is_prophet_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PROPHET_2_AVAILABLE


def prophet_2_memory_add(text: str, namespace: str = "prophet_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Prophet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prophet_2_memory_search(query: str, namespace: str = "prophet_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Prophet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def prophet_2_get_info() -> dict:
    """Return Prophet integration info for discovery/registry."""
    info = {
        "name": "Prophet",
        "repo": "https://github.com/meta/prophet",
        "license": "MIT",
        "package": "prophet",
        "available": _PROPHET_2_AVAILABLE,
        "load_error": _PROPHET_2_IMPORT_ERROR,
        "capabilities": [
            "is_prophet_2_available",
            "prophet_2_memory_add",
            "prophet_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_prophet_2_available",
    "prophet_2_memory_add",
    "prophet_2_memory_search",
    "prophet_2_get_info",
]

if _PROPHET_2_AVAILABLE:
    _logger.info("Prophet integration loaded")
else:
    _logger.debug("Prophet not available - no-op bridge")
