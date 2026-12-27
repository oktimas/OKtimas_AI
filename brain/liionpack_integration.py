"""liionpack integration for OKTIMAS.

liionpack (MIT License) [827] — optional Python package bridge with OKTIMAS memory.
https://github.com/pybamm-team/liionpack

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LIIONPACK_AVAILABLE = False
_LIIONPACK_IMPORT_ERROR = None
try:
    import liionpack  # type: ignore
    _LIIONPACK_AVAILABLE = True
    _LIIONPACK_IMPORT_ERROR = None
except BaseException as exc:
    _LIIONPACK_AVAILABLE = False
    _LIIONPACK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.liionpack")
_ENV_REQUIRED = ()


def is_liionpack_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LIIONPACK_AVAILABLE


def liionpack_memory_add(text: str, namespace: str = "liionpack") -> str:
    """Store a note in the OKTIMAS memory layer under the liionpack namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def liionpack_memory_search(query: str, namespace: str = "liionpack", k: int = 3) -> list:
    """Search OKTIMAS memory for liionpack notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def liionpack_get_info() -> dict:
    """Return liionpack integration info for discovery/registry."""
    info = {
        "name": "liionpack",
        "repo": "https://github.com/pybamm-team/liionpack",
        "license": "MIT License",
        "package": "liionpack",
        "available": _LIIONPACK_AVAILABLE,
        "load_error": _LIIONPACK_IMPORT_ERROR,
        "capabilities": [
            "is_liionpack_available",
            "liionpack_memory_add",
            "liionpack_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_liionpack_available",
    "liionpack_memory_add",
    "liionpack_memory_search",
    "liionpack_get_info",
]

if _LIIONPACK_AVAILABLE:
    _logger.info("liionpack integration loaded")
else:
    _logger.debug("liionpack not available - no-op bridge")
