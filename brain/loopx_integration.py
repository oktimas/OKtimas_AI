"""loopx integration for OKTIMAS.

loopx (Apache-2.0) [64] — optional Python package bridge with OKTIMAS memory.
https://github.com/loopx-project/loopx

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LOOPX_AVAILABLE = False
_LOOPX_IMPORT_ERROR = None
try:
    import loopx  # type: ignore
    _LOOPX_AVAILABLE = True
    _LOOPX_IMPORT_ERROR = None
except BaseException as exc:
    _LOOPX_AVAILABLE = False
    _LOOPX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.loopx")
_ENV_REQUIRED = ('LOOPX_URL',)


def is_loopx_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LOOPX_AVAILABLE


def loopx_memory_add(text: str, namespace: str = "loopx") -> str:
    """Store a note in the OKTIMAS memory layer under the loopx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def loopx_memory_search(query: str, namespace: str = "loopx", k: int = 3) -> list:
    """Search OKTIMAS memory for loopx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def loopx_get_info() -> dict:
    """Return loopx integration info for discovery/registry."""
    info = {
        "name": "loopx",
        "repo": "https://github.com/loopx-project/loopx",
        "license": "Apache-2.0",
        "package": "loopx",
        "available": _LOOPX_AVAILABLE,
        "load_error": _LOOPX_IMPORT_ERROR,
        "capabilities": [
            "is_loopx_available",
            "loopx_memory_add",
            "loopx_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_loopx_available",
    "loopx_memory_add",
    "loopx_memory_search",
    "loopx_get_info",
]

if _LOOPX_AVAILABLE:
    _logger.info("loopx integration loaded")
else:
    _logger.debug("loopx not available - no-op bridge")
