"""danielgatis/rembg integration for OKTIMAS.

danielgatis/rembg (MIT) [1242] — optional Python package bridge with OKTIMAS memory.
https://github.com/danielgatis/rembg

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_REMBG_2_AVAILABLE = False
_REMBG_2_IMPORT_ERROR = None
try:
    import rembg  # type: ignore
    _REMBG_2_AVAILABLE = True
    _REMBG_2_IMPORT_ERROR = None
except BaseException as exc:
    _REMBG_2_AVAILABLE = False
    _REMBG_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rembg_2")
_ENV_REQUIRED = ()


def is_rembg_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _REMBG_2_AVAILABLE


def rembg_2_memory_add(text: str, namespace: str = "rembg_2") -> str:
    """Store a note in the OKTIMAS memory layer under the danielgatis/rembg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rembg_2_memory_search(query: str, namespace: str = "rembg_2", k: int = 3) -> list:
    """Search OKTIMAS memory for danielgatis/rembg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rembg_2_get_info() -> dict:
    """Return danielgatis/rembg integration info for discovery/registry."""
    info = {
        "name": "danielgatis/rembg",
        "repo": "https://github.com/danielgatis/rembg",
        "license": "MIT",
        "package": "rembg",
        "available": _REMBG_2_AVAILABLE,
        "load_error": _REMBG_2_IMPORT_ERROR,
        "capabilities": [
            "is_rembg_2_available",
            "rembg_2_memory_add",
            "rembg_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rembg_2_available",
    "rembg_2_memory_add",
    "rembg_2_memory_search",
    "rembg_2_get_info",
]

if _REMBG_2_AVAILABLE:
    _logger.info("danielgatis/rembg integration loaded")
else:
    _logger.debug("danielgatis/rembg not available - no-op bridge")
