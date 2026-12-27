"""MoviePy integration for OKTIMAS.

MoviePy (MIT License) [921] — optional Python package bridge with OKTIMAS memory.
https://github.com/Zulko/moviepy

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MOVIEPY_AVAILABLE = False
_MOVIEPY_IMPORT_ERROR = None
try:
    import moviepy  # type: ignore
    _MOVIEPY_AVAILABLE = True
    _MOVIEPY_IMPORT_ERROR = None
except BaseException as exc:
    _MOVIEPY_AVAILABLE = False
    _MOVIEPY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.moviepy")
_ENV_REQUIRED = ()


def is_moviepy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MOVIEPY_AVAILABLE


def moviepy_memory_add(text: str, namespace: str = "moviepy") -> str:
    """Store a note in the OKTIMAS memory layer under the MoviePy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def moviepy_memory_search(query: str, namespace: str = "moviepy", k: int = 3) -> list:
    """Search OKTIMAS memory for MoviePy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def moviepy_get_info() -> dict:
    """Return MoviePy integration info for discovery/registry."""
    info = {
        "name": "MoviePy",
        "repo": "https://github.com/Zulko/moviepy",
        "license": "MIT License",
        "package": "moviepy",
        "available": _MOVIEPY_AVAILABLE,
        "load_error": _MOVIEPY_IMPORT_ERROR,
        "capabilities": [
            "is_moviepy_available",
            "moviepy_memory_add",
            "moviepy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_moviepy_available",
    "moviepy_memory_add",
    "moviepy_memory_search",
    "moviepy_get_info",
]

if _MOVIEPY_AVAILABLE:
    _logger.info("MoviePy integration loaded")
else:
    _logger.debug("MoviePy not available - no-op bridge")
