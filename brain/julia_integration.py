"""Julia integration for OKTIMAS.

Julia (MIT) [1057] — optional Python package bridge with OKTIMAS memory.
https://github.com/JuliaLang/julia

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_JULIA_AVAILABLE = False
_JULIA_IMPORT_ERROR = None
try:
    import julia  # type: ignore
    _JULIA_AVAILABLE = True
    _JULIA_IMPORT_ERROR = None
except BaseException as exc:
    _JULIA_AVAILABLE = False
    _JULIA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.julia")
_ENV_REQUIRED = ()


def is_julia_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _JULIA_AVAILABLE


def julia_memory_add(text: str, namespace: str = "julia") -> str:
    """Store a note in the OKTIMAS memory layer under the Julia namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def julia_memory_search(query: str, namespace: str = "julia", k: int = 3) -> list:
    """Search OKTIMAS memory for Julia notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def julia_get_info() -> dict:
    """Return Julia integration info for discovery/registry."""
    info = {
        "name": "Julia",
        "repo": "https://github.com/JuliaLang/julia",
        "license": "MIT",
        "package": "julia",
        "available": _JULIA_AVAILABLE,
        "load_error": _JULIA_IMPORT_ERROR,
        "capabilities": [
            "is_julia_available",
            "julia_memory_add",
            "julia_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_julia_available",
    "julia_memory_add",
    "julia_memory_search",
    "julia_get_info",
]

if _JULIA_AVAILABLE:
    _logger.info("Julia integration loaded")
else:
    _logger.debug("Julia not available - no-op bridge")
