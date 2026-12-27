"""Triton integration for OKTIMAS.

Triton (MIT) [B162] — optional Python package bridge with OKTIMAS memory.
https://github.com/triton-lang/triton

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TRITON_AVAILABLE = False
_TRITON_IMPORT_ERROR = None
try:
    import triton  # type: ignore
    _TRITON_AVAILABLE = True
    _TRITON_IMPORT_ERROR = None
except Exception as exc:
    _TRITON_AVAILABLE = False
    _TRITON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.triton")
_ENV_REQUIRED = ()


def is_triton_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TRITON_AVAILABLE


def triton_memory_add(text: str, namespace: str = "triton") -> str:
    """Store a note in the OKTIMAS memory layer under the Triton namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def triton_memory_search(query: str, namespace: str = "triton", k: int = 3) -> list:
    """Search OKTIMAS memory for Triton notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def triton_get_info() -> dict:
    """Return Triton integration info for discovery/registry."""
    info = {
        "name": "Triton",
        "repo": "https://github.com/triton-lang/triton",
        "license": "MIT",
        "package": "triton",
        "available": _TRITON_AVAILABLE,
        "load_error": _TRITON_IMPORT_ERROR,
        "capabilities": [
            "is_triton_available",
            "triton_memory_add",
            "triton_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_triton_available",
    "triton_memory_add",
    "triton_memory_search",
    "triton_get_info",
]

if _TRITON_AVAILABLE:
    _logger.info("Triton integration loaded")
else:
    _logger.debug("Triton not available - no-op bridge")
