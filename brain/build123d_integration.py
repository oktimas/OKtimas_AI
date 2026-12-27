"""build123d integration for OKTIMAS.

build123d (Apache-2.0) [879] — optional Python package bridge with OKTIMAS memory.
https://github.com/gumyr/build123d

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BUILD123D_AVAILABLE = False
_BUILD123D_IMPORT_ERROR = None
try:
    import build123d  # type: ignore
    _BUILD123D_AVAILABLE = True
    _BUILD123D_IMPORT_ERROR = None
except BaseException as exc:
    _BUILD123D_AVAILABLE = False
    _BUILD123D_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.build123d")
_ENV_REQUIRED = ()


def is_build123d_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BUILD123D_AVAILABLE


def build123d_memory_add(text: str, namespace: str = "build123d") -> str:
    """Store a note in the OKTIMAS memory layer under the build123d namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def build123d_memory_search(query: str, namespace: str = "build123d", k: int = 3) -> list:
    """Search OKTIMAS memory for build123d notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def build123d_get_info() -> dict:
    """Return build123d integration info for discovery/registry."""
    info = {
        "name": "build123d",
        "repo": "https://github.com/gumyr/build123d",
        "license": "Apache-2.0",
        "package": "build123d",
        "available": _BUILD123D_AVAILABLE,
        "load_error": _BUILD123D_IMPORT_ERROR,
        "capabilities": [
            "is_build123d_available",
            "build123d_memory_add",
            "build123d_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_build123d_available",
    "build123d_memory_add",
    "build123d_memory_search",
    "build123d_get_info",
]

if _BUILD123D_AVAILABLE:
    _logger.info("build123d integration loaded")
else:
    _logger.debug("build123d not available - no-op bridge")
