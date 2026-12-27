"""ag2 integration for OKTIMAS.

ag2 (Apache-2.0) [6] — optional Python package bridge with OKTIMAS memory.
https://github.com/ag2ai/ag2

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AG2_I_AVAILABLE = False
_AG2_I_IMPORT_ERROR = None
try:
    import ag2  # type: ignore
    _AG2_I_AVAILABLE = True
    _AG2_I_IMPORT_ERROR = None
except BaseException as exc:
    _AG2_I_AVAILABLE = False
    _AG2_I_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ag2_i")
_ENV_REQUIRED = ('AG2_I_URL',)


def is_ag2_i_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AG2_I_AVAILABLE


def ag2_i_memory_add(text: str, namespace: str = "ag2_i") -> str:
    """Store a note in the OKTIMAS memory layer under the ag2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ag2_i_memory_search(query: str, namespace: str = "ag2_i", k: int = 3) -> list:
    """Search OKTIMAS memory for ag2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ag2_i_get_info() -> dict:
    """Return ag2 integration info for discovery/registry."""
    info = {
        "name": "ag2",
        "repo": "https://github.com/ag2ai/ag2",
        "license": "Apache-2.0",
        "package": "ag2",
        "available": _AG2_I_AVAILABLE,
        "load_error": _AG2_I_IMPORT_ERROR,
        "capabilities": [
            "is_ag2_i_available",
            "ag2_i_memory_add",
            "ag2_i_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ag2_i_available",
    "ag2_i_memory_add",
    "ag2_i_memory_search",
    "ag2_i_get_info",
]

if _AG2_I_AVAILABLE:
    _logger.info("ag2 integration loaded")
else:
    _logger.debug("ag2 not available - no-op bridge")
