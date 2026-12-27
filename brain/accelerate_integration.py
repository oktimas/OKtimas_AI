"""Accelerate integration for OKTIMAS.

Accelerate (Apache-2.0) [B181] — optional Python package bridge with OKTIMAS memory.
https://github.com/huggingface/accelerate

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ACCELERATE_AVAILABLE = False
_ACCELERATE_IMPORT_ERROR = None
try:
    import accelerate  # type: ignore
    _ACCELERATE_AVAILABLE = True
    _ACCELERATE_IMPORT_ERROR = None
except Exception as exc:
    _ACCELERATE_AVAILABLE = False
    _ACCELERATE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.accelerate")
_ENV_REQUIRED = ()


def is_accelerate_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ACCELERATE_AVAILABLE


def accelerate_memory_add(text: str, namespace: str = "accelerate") -> str:
    """Store a note in the OKTIMAS memory layer under the Accelerate namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def accelerate_memory_search(query: str, namespace: str = "accelerate", k: int = 3) -> list:
    """Search OKTIMAS memory for Accelerate notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def accelerate_get_info() -> dict:
    """Return Accelerate integration info for discovery/registry."""
    info = {
        "name": "Accelerate",
        "repo": "https://github.com/huggingface/accelerate",
        "license": "Apache-2.0",
        "package": "accelerate",
        "available": _ACCELERATE_AVAILABLE,
        "load_error": _ACCELERATE_IMPORT_ERROR,
        "capabilities": [
            "is_accelerate_available",
            "accelerate_memory_add",
            "accelerate_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_accelerate_available",
    "accelerate_memory_add",
    "accelerate_memory_search",
    "accelerate_get_info",
]

if _ACCELERATE_AVAILABLE:
    _logger.info("Accelerate integration loaded")
else:
    _logger.debug("Accelerate not available - no-op bridge")
