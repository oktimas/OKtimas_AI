"""ONNX Runtime integration for OKTIMAS.

ONNX Runtime (MIT) [B165] — optional Python package bridge with OKTIMAS memory.
https://github.com/microsoft/onnxruntime

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ONNXRUNTIME_AVAILABLE = False
_ONNXRUNTIME_IMPORT_ERROR = None
try:
    import onnxruntime  # type: ignore
    _ONNXRUNTIME_AVAILABLE = True
    _ONNXRUNTIME_IMPORT_ERROR = None
except Exception as exc:
    _ONNXRUNTIME_AVAILABLE = False
    _ONNXRUNTIME_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.onnxruntime")
_ENV_REQUIRED = ()


def is_onnxruntime_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ONNXRUNTIME_AVAILABLE


def onnxruntime_memory_add(text: str, namespace: str = "onnxruntime") -> str:
    """Store a note in the OKTIMAS memory layer under the ONNX Runtime namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def onnxruntime_memory_search(query: str, namespace: str = "onnxruntime", k: int = 3) -> list:
    """Search OKTIMAS memory for ONNX Runtime notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def onnxruntime_get_info() -> dict:
    """Return ONNX Runtime integration info for discovery/registry."""
    info = {
        "name": "ONNX Runtime",
        "repo": "https://github.com/microsoft/onnxruntime",
        "license": "MIT",
        "package": "onnxruntime",
        "available": _ONNXRUNTIME_AVAILABLE,
        "load_error": _ONNXRUNTIME_IMPORT_ERROR,
        "capabilities": [
            "is_onnxruntime_available",
            "onnxruntime_memory_add",
            "onnxruntime_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_onnxruntime_available",
    "onnxruntime_memory_add",
    "onnxruntime_memory_search",
    "onnxruntime_get_info",
]

if _ONNXRUNTIME_AVAILABLE:
    _logger.info("ONNX Runtime integration loaded")
else:
    _logger.debug("ONNX Runtime not available - no-op bridge")
