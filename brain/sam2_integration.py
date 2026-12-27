"""SAM 2 integration for OKTIMAS.

SAM 2 (Apache 2.0) [903] — optional Python package bridge with OKTIMAS memory.
https://github.com/facebookresearch/sam2

License: Apache 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SAM2_AVAILABLE = False
_SAM2_IMPORT_ERROR = None
try:
    import sam2  # type: ignore
    _SAM2_AVAILABLE = True
    _SAM2_IMPORT_ERROR = None
except BaseException as exc:
    _SAM2_AVAILABLE = False
    _SAM2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.sam2")
_ENV_REQUIRED = ()


def is_sam2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SAM2_AVAILABLE


def sam2_memory_add(text: str, namespace: str = "sam2") -> str:
    """Store a note in the OKTIMAS memory layer under the SAM 2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sam2_memory_search(query: str, namespace: str = "sam2", k: int = 3) -> list:
    """Search OKTIMAS memory for SAM 2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sam2_get_info() -> dict:
    """Return SAM 2 integration info for discovery/registry."""
    info = {
        "name": "SAM 2",
        "repo": "https://github.com/facebookresearch/sam2",
        "license": "Apache 2.0",
        "package": "sam2",
        "available": _SAM2_AVAILABLE,
        "load_error": _SAM2_IMPORT_ERROR,
        "capabilities": [
            "is_sam2_available",
            "sam2_memory_add",
            "sam2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_sam2_available",
    "sam2_memory_add",
    "sam2_memory_search",
    "sam2_get_info",
]

if _SAM2_AVAILABLE:
    _logger.info("SAM 2 integration loaded")
else:
    _logger.debug("SAM 2 not available - no-op bridge")
