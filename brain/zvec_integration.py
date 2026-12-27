"""zvec integration for OKTIMAS.

zvec (Apache-2.0) [21] — optional Python package bridge with OKTIMAS memory.
https://github.com/alibaba/zvec

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ZVEC_AVAILABLE = False
_ZVEC_IMPORT_ERROR = None
try:
    import zvec  # type: ignore
    _ZVEC_AVAILABLE = True
    _ZVEC_IMPORT_ERROR = None
except BaseException as exc:
    _ZVEC_AVAILABLE = False
    _ZVEC_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.zvec")
_ENV_REQUIRED = ('ZVEC_URL',)


def is_zvec_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ZVEC_AVAILABLE


def zvec_memory_add(text: str, namespace: str = "zvec") -> str:
    """Store a note in the OKTIMAS memory layer under the zvec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zvec_memory_search(query: str, namespace: str = "zvec", k: int = 3) -> list:
    """Search OKTIMAS memory for zvec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zvec_get_info() -> dict:
    """Return zvec integration info for discovery/registry."""
    info = {
        "name": "zvec",
        "repo": "https://github.com/alibaba/zvec",
        "license": "Apache-2.0",
        "package": "zvec",
        "available": _ZVEC_AVAILABLE,
        "load_error": _ZVEC_IMPORT_ERROR,
        "capabilities": [
            "is_zvec_available",
            "zvec_memory_add",
            "zvec_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_zvec_available",
    "zvec_memory_add",
    "zvec_memory_search",
    "zvec_get_info",
]

if _ZVEC_AVAILABLE:
    _logger.info("zvec integration loaded")
else:
    _logger.debug("zvec not available - no-op bridge")
