"""Segment Anything integration for OKTIMAS.

Segment Anything (Apache-2.0) [302] — optional Python package bridge with OKTIMAS memory.
https://github.com/facebookresearch/segment-anything

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SEGMENT_ANYTHING_AVAILABLE = False
_SEGMENT_ANYTHING_IMPORT_ERROR = None
try:
    import segment_anything  # type: ignore
    _SEGMENT_ANYTHING_AVAILABLE = True
    _SEGMENT_ANYTHING_IMPORT_ERROR = None
except Exception as exc:
    _SEGMENT_ANYTHING_AVAILABLE = False
    _SEGMENT_ANYTHING_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.segment_anything")
_ENV_REQUIRED = ()


def is_segment_anything_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SEGMENT_ANYTHING_AVAILABLE


def segment_anything_memory_add(text: str, namespace: str = "segment_anything") -> str:
    """Store a note in the OKTIMAS memory layer under the Segment Anything namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def segment_anything_memory_search(query: str, namespace: str = "segment_anything", k: int = 3) -> list:
    """Search OKTIMAS memory for Segment Anything notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def segment_anything_get_info() -> dict:
    """Return Segment Anything integration info for discovery/registry."""
    info = {
        "name": "Segment Anything",
        "repo": "https://github.com/facebookresearch/segment-anything",
        "license": "Apache-2.0",
        "package": "segment-anything",
        "available": _SEGMENT_ANYTHING_AVAILABLE,
        "load_error": _SEGMENT_ANYTHING_IMPORT_ERROR,
        "capabilities": [
            "is_segment_anything_available",
            "segment_anything_memory_add",
            "segment_anything_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_segment_anything_available",
    "segment_anything_memory_add",
    "segment_anything_memory_search",
    "segment_anything_get_info",
]

if _SEGMENT_ANYTHING_AVAILABLE:
    _logger.info("Segment Anything integration loaded")
else:
    _logger.debug("Segment Anything not available - no-op bridge")
