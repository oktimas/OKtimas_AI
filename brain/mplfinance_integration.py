"""mplfinance integration for OKTIMAS.

mplfinance (BSD-style) [603] — optional Python package bridge with OKTIMAS memory.
https://github.com/matplotlib/mplfinance

License: BSD-style. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MPLFINANCE_AVAILABLE = False
_MPLFINANCE_IMPORT_ERROR = None
try:
    import mplfinance  # type: ignore
    _MPLFINANCE_AVAILABLE = True
    _MPLFINANCE_IMPORT_ERROR = None
except BaseException as exc:
    _MPLFINANCE_AVAILABLE = False
    _MPLFINANCE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mplfinance")
_ENV_REQUIRED = ()


def is_mplfinance_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MPLFINANCE_AVAILABLE


def mplfinance_memory_add(text: str, namespace: str = "mplfinance") -> str:
    """Store a note in the OKTIMAS memory layer under the mplfinance namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mplfinance_memory_search(query: str, namespace: str = "mplfinance", k: int = 3) -> list:
    """Search OKTIMAS memory for mplfinance notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mplfinance_get_info() -> dict:
    """Return mplfinance integration info for discovery/registry."""
    info = {
        "name": "mplfinance",
        "repo": "https://github.com/matplotlib/mplfinance",
        "license": "BSD-style",
        "package": "mplfinance",
        "available": _MPLFINANCE_AVAILABLE,
        "load_error": _MPLFINANCE_IMPORT_ERROR,
        "capabilities": [
            "is_mplfinance_available",
            "mplfinance_memory_add",
            "mplfinance_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mplfinance_available",
    "mplfinance_memory_add",
    "mplfinance_memory_search",
    "mplfinance_get_info",
]

if _MPLFINANCE_AVAILABLE:
    _logger.info("mplfinance integration loaded")
else:
    _logger.debug("mplfinance not available - no-op bridge")
