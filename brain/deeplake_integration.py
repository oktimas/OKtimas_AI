"""deeplake integration for OKTIMAS.

deeplake (Apache-2.0) [44] — optional Python package bridge with OKTIMAS memory.
https://github.com/activeloopai/deeplake

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DEEPLAKE_AVAILABLE = False
_DEEPLAKE_IMPORT_ERROR = None
try:
    import deeplake  # type: ignore
    _DEEPLAKE_AVAILABLE = True
    _DEEPLAKE_IMPORT_ERROR = None
except BaseException as exc:
    _DEEPLAKE_AVAILABLE = False
    _DEEPLAKE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.deeplake")
_ENV_REQUIRED = ('DEEPLAKE_URL',)


def is_deeplake_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DEEPLAKE_AVAILABLE


def deeplake_memory_add(text: str, namespace: str = "deeplake") -> str:
    """Store a note in the OKTIMAS memory layer under the deeplake namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deeplake_memory_search(query: str, namespace: str = "deeplake", k: int = 3) -> list:
    """Search OKTIMAS memory for deeplake notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deeplake_get_info() -> dict:
    """Return deeplake integration info for discovery/registry."""
    info = {
        "name": "deeplake",
        "repo": "https://github.com/activeloopai/deeplake",
        "license": "Apache-2.0",
        "package": "deeplake",
        "available": _DEEPLAKE_AVAILABLE,
        "load_error": _DEEPLAKE_IMPORT_ERROR,
        "capabilities": [
            "is_deeplake_available",
            "deeplake_memory_add",
            "deeplake_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_deeplake_available",
    "deeplake_memory_add",
    "deeplake_memory_search",
    "deeplake_get_info",
]

if _DEEPLAKE_AVAILABLE:
    _logger.info("deeplake integration loaded")
else:
    _logger.debug("deeplake not available - no-op bridge")
