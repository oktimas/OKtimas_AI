"""MMSegmentation integration for OKTIMAS.

MMSegmentation (Apache License 2.0) [900] — optional Python package bridge with OKTIMAS memory.
https://github.com/open-mmlab/mmsegmentation

License: Apache License 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MMSEGMENTATION_AVAILABLE = False
_MMSEGMENTATION_IMPORT_ERROR = None
try:
    import mmseg  # type: ignore
    _MMSEGMENTATION_AVAILABLE = True
    _MMSEGMENTATION_IMPORT_ERROR = None
except BaseException as exc:
    _MMSEGMENTATION_AVAILABLE = False
    _MMSEGMENTATION_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mmsegmentation")
_ENV_REQUIRED = ()


def is_mmsegmentation_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MMSEGMENTATION_AVAILABLE


def mmsegmentation_memory_add(text: str, namespace: str = "mmsegmentation") -> str:
    """Store a note in the OKTIMAS memory layer under the MMSegmentation namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mmsegmentation_memory_search(query: str, namespace: str = "mmsegmentation", k: int = 3) -> list:
    """Search OKTIMAS memory for MMSegmentation notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mmsegmentation_get_info() -> dict:
    """Return MMSegmentation integration info for discovery/registry."""
    info = {
        "name": "MMSegmentation",
        "repo": "https://github.com/open-mmlab/mmsegmentation",
        "license": "Apache License 2.0",
        "package": "mmsegmentation",
        "available": _MMSEGMENTATION_AVAILABLE,
        "load_error": _MMSEGMENTATION_IMPORT_ERROR,
        "capabilities": [
            "is_mmsegmentation_available",
            "mmsegmentation_memory_add",
            "mmsegmentation_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mmsegmentation_available",
    "mmsegmentation_memory_add",
    "mmsegmentation_memory_search",
    "mmsegmentation_get_info",
]

if _MMSEGMENTATION_AVAILABLE:
    _logger.info("MMSegmentation integration loaded")
else:
    _logger.debug("MMSegmentation not available - no-op bridge")
