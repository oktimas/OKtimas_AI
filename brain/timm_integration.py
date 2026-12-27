"""timm integration for OKTIMAS.

timm (Apache-2.0) [158] — optional Python package bridge with OKTIMAS memory.
https://github.com/huggingface/pytorch-image-models

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TIMM_AVAILABLE = False
_TIMM_IMPORT_ERROR = None
try:
    import timm  # type: ignore
    _TIMM_AVAILABLE = True
    _TIMM_IMPORT_ERROR = None
except BaseException as exc:
    _TIMM_AVAILABLE = False
    _TIMM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.timm")
_ENV_REQUIRED = ('TIMM_URL',)


def is_timm_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TIMM_AVAILABLE


def timm_memory_add(text: str, namespace: str = "timm") -> str:
    """Store a note in the OKTIMAS memory layer under the timm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def timm_memory_search(query: str, namespace: str = "timm", k: int = 3) -> list:
    """Search OKTIMAS memory for timm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def timm_get_info() -> dict:
    """Return timm integration info for discovery/registry."""
    info = {
        "name": "timm",
        "repo": "https://github.com/huggingface/pytorch-image-models",
        "license": "Apache-2.0",
        "package": "timm",
        "available": _TIMM_AVAILABLE,
        "load_error": _TIMM_IMPORT_ERROR,
        "capabilities": [
            "is_timm_available",
            "timm_memory_add",
            "timm_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_timm_available",
    "timm_memory_add",
    "timm_memory_search",
    "timm_get_info",
]

if _TIMM_AVAILABLE:
    _logger.info("timm integration loaded")
else:
    _logger.debug("timm not available - no-op bridge")
