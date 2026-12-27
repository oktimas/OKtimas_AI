"""facebookresearch/demucs integration for OKTIMAS.

facebookresearch/demucs (MIT) [1645] — optional Python package bridge with OKTIMAS memory.
https://github.com/facebookresearch/demucs

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DEMUCS_AVAILABLE = False
_DEMUCS_IMPORT_ERROR = None
try:
    import demucs  # type: ignore
    _DEMUCS_AVAILABLE = True
    _DEMUCS_IMPORT_ERROR = None
except Exception as exc:
    _DEMUCS_AVAILABLE = False
    _DEMUCS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.demucs")
_ENV_REQUIRED = ()


def is_demucs_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DEMUCS_AVAILABLE


def demucs_memory_add(text: str, namespace: str = "demucs") -> str:
    """Store a note in the OKTIMAS memory layer under the facebookresearch/demucs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def demucs_memory_search(query: str, namespace: str = "demucs", k: int = 3) -> list:
    """Search OKTIMAS memory for facebookresearch/demucs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def demucs_get_info() -> dict:
    """Return facebookresearch/demucs integration info for discovery/registry."""
    info = {
        "name": "facebookresearch/demucs",
        "repo": "https://github.com/facebookresearch/demucs",
        "license": "MIT",
        "package": "demucs",
        "available": _DEMUCS_AVAILABLE,
        "load_error": _DEMUCS_IMPORT_ERROR,
        "capabilities": [
            "is_demucs_available",
            "demucs_memory_add",
            "demucs_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_demucs_available",
    "demucs_memory_add",
    "demucs_memory_search",
    "demucs_get_info",
]

if _DEMUCS_AVAILABLE:
    _logger.info("facebookresearch/demucs integration loaded")
else:
    _logger.debug("facebookresearch/demucs not available - no-op bridge")
