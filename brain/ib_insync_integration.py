"""ib_insync integration for OKTIMAS.

ib_insync (BSD) [594] — optional Python package bridge with OKTIMAS memory.
https://github.com/erdewit/ib_insync

License: BSD. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_IB_INSYNC_AVAILABLE = False
_IB_INSYNC_IMPORT_ERROR = None
try:
    import ib_insync  # type: ignore
    _IB_INSYNC_AVAILABLE = True
    _IB_INSYNC_IMPORT_ERROR = None
except BaseException as exc:
    _IB_INSYNC_AVAILABLE = False
    _IB_INSYNC_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ib_insync")
_ENV_REQUIRED = ()


def is_ib_insync_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _IB_INSYNC_AVAILABLE


def ib_insync_memory_add(text: str, namespace: str = "ib_insync") -> str:
    """Store a note in the OKTIMAS memory layer under the ib_insync namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ib_insync_memory_search(query: str, namespace: str = "ib_insync", k: int = 3) -> list:
    """Search OKTIMAS memory for ib_insync notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ib_insync_get_info() -> dict:
    """Return ib_insync integration info for discovery/registry."""
    info = {
        "name": "ib_insync",
        "repo": "https://github.com/erdewit/ib_insync",
        "license": "BSD",
        "package": "ib_insync",
        "available": _IB_INSYNC_AVAILABLE,
        "load_error": _IB_INSYNC_IMPORT_ERROR,
        "capabilities": [
            "is_ib_insync_available",
            "ib_insync_memory_add",
            "ib_insync_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ib_insync_available",
    "ib_insync_memory_add",
    "ib_insync_memory_search",
    "ib_insync_get_info",
]

if _IB_INSYNC_AVAILABLE:
    _logger.info("ib_insync integration loaded")
else:
    _logger.debug("ib_insync not available - no-op bridge")
