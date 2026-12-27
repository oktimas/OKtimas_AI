"""ONNX integration for OKTIMAS.

ONNX (Apache-2.0) [B164] — optional Python package bridge with OKTIMAS memory.
https://github.com/onnx/onnx

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ONNX_AVAILABLE = False
_ONNX_IMPORT_ERROR = None
try:
    import onnx  # type: ignore
    _ONNX_AVAILABLE = True
    _ONNX_IMPORT_ERROR = None
except Exception as exc:
    _ONNX_AVAILABLE = False
    _ONNX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.onnx")
_ENV_REQUIRED = ()


def is_onnx_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ONNX_AVAILABLE


def onnx_memory_add(text: str, namespace: str = "onnx") -> str:
    """Store a note in the OKTIMAS memory layer under the ONNX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def onnx_memory_search(query: str, namespace: str = "onnx", k: int = 3) -> list:
    """Search OKTIMAS memory for ONNX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def onnx_get_info() -> dict:
    """Return ONNX integration info for discovery/registry."""
    info = {
        "name": "ONNX",
        "repo": "https://github.com/onnx/onnx",
        "license": "Apache-2.0",
        "package": "onnx",
        "available": _ONNX_AVAILABLE,
        "load_error": _ONNX_IMPORT_ERROR,
        "capabilities": [
            "is_onnx_available",
            "onnx_memory_add",
            "onnx_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_onnx_available",
    "onnx_memory_add",
    "onnx_memory_search",
    "onnx_get_info",
]

if _ONNX_AVAILABLE:
    _logger.info("ONNX integration loaded")
else:
    _logger.debug("ONNX not available - no-op bridge")
