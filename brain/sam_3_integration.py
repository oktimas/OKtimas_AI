"""SAM 3 integration for OKTIMAS.

SAM 3 (MIT License) [146] — optional Python package bridge with OKTIMAS memory.
https://github.com/facebookresearch/sam3

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SAM_3_AVAILABLE = False
_SAM_3_IMPORT_ERROR = None
try:
    import sam3  # type: ignore
    _SAM_3_AVAILABLE = True
    _SAM_3_IMPORT_ERROR = None
except BaseException as exc:
    _SAM_3_AVAILABLE = False
    _SAM_3_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.sam_3")
_ENV_REQUIRED = ('SAM_3_URL',)


def is_sam_3_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SAM_3_AVAILABLE


def sam_3_memory_add(text: str, namespace: str = "sam_3") -> str:
    """Store a note in the OKTIMAS memory layer under the SAM 3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sam_3_memory_search(query: str, namespace: str = "sam_3", k: int = 3) -> list:
    """Search OKTIMAS memory for SAM 3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sam_3_get_info() -> dict:
    """Return SAM 3 integration info for discovery/registry."""
    info = {
        "name": "SAM 3",
        "repo": "https://github.com/facebookresearch/sam3",
        "license": "MIT License",
        "package": "sam3",
        "available": _SAM_3_AVAILABLE,
        "load_error": _SAM_3_IMPORT_ERROR,
        "capabilities": [
            "is_sam_3_available",
            "sam_3_memory_add",
            "sam_3_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_sam_3_available",
    "sam_3_memory_add",
    "sam_3_memory_search",
    "sam_3_get_info",
]

if _SAM_3_AVAILABLE:
    _logger.info("SAM 3 integration loaded")
else:
    _logger.debug("SAM 3 not available - no-op bridge")
