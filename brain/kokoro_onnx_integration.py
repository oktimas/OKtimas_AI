"""thewh1teagle/kokoro-onnx integration for OKTIMAS.

thewh1teagle/kokoro-onnx (unverified) [1075] — optional Python package bridge with OKTIMAS memory.
https://github.com/thewh1teagle/kokoro-onnx

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_KOKORO_ONNX_AVAILABLE = False
_KOKORO_ONNX_IMPORT_ERROR = None
try:
    import kokoro_onnx  # type: ignore
    _KOKORO_ONNX_AVAILABLE = True
    _KOKORO_ONNX_IMPORT_ERROR = None
except BaseException as exc:
    _KOKORO_ONNX_AVAILABLE = False
    _KOKORO_ONNX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.kokoro_onnx")
_ENV_REQUIRED = ()


def is_kokoro_onnx_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _KOKORO_ONNX_AVAILABLE


def kokoro_onnx_memory_add(text: str, namespace: str = "kokoro_onnx") -> str:
    """Store a note in the OKTIMAS memory layer under the thewh1teagle/kokoro-onnx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kokoro_onnx_memory_search(query: str, namespace: str = "kokoro_onnx", k: int = 3) -> list:
    """Search OKTIMAS memory for thewh1teagle/kokoro-onnx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kokoro_onnx_get_info() -> dict:
    """Return thewh1teagle/kokoro-onnx integration info for discovery/registry."""
    info = {
        "name": "thewh1teagle/kokoro-onnx",
        "repo": "https://github.com/thewh1teagle/kokoro-onnx",
        "license": "unverified",
        "package": "kokoro-onnx",
        "available": _KOKORO_ONNX_AVAILABLE,
        "load_error": _KOKORO_ONNX_IMPORT_ERROR,
        "capabilities": [
            "is_kokoro_onnx_available",
            "kokoro_onnx_memory_add",
            "kokoro_onnx_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_kokoro_onnx_available",
    "kokoro_onnx_memory_add",
    "kokoro_onnx_memory_search",
    "kokoro_onnx_get_info",
]

if _KOKORO_ONNX_AVAILABLE:
    _logger.info("thewh1teagle/kokoro-onnx integration loaded")
else:
    _logger.debug("thewh1teagle/kokoro-onnx not available - no-op bridge")
