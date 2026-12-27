"""TensorRT integration for OKTIMAS.

TensorRT (Proprietary) [353] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nvidia/tensorrt

License: Proprietary. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TENSORRT_URL',)
_TENSORRT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TENSORRT_ENDPOINT = _val
        break
_TENSORRT_AVAILABLE = bool(_TENSORRT_ENDPOINT)
_TENSORRT_IMPORT_ERROR = None if _TENSORRT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TensorRT adapter"
)


_logger = logging.getLogger("oktimas.tensorrt")


def is_tensorrt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TENSORRT_AVAILABLE


def tensorrt_memory_add(text: str, namespace: str = "tensorrt") -> str:
    """Store a note in the OKTIMAS memory layer under the TensorRT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tensorrt_memory_search(query: str, namespace: str = "tensorrt", k: int = 3) -> list:
    """Search OKTIMAS memory for TensorRT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tensorrt_get_info() -> dict:
    """Return TensorRT integration info for discovery/registry."""
    return {
        "name": "TensorRT",
        "repo": "https://github.com/nvidia/tensorrt",
        "license": "Proprietary",
        "kind": "adapter",
        "available": _TENSORRT_AVAILABLE,
        "load_error": _TENSORRT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tensorrt_available",
            "tensorrt_memory_add",
            "tensorrt_memory_search",
        ],
    }


__all__ = [
    "is_tensorrt_available",
    "tensorrt_memory_add",
    "tensorrt_memory_search",
    "tensorrt_get_info",
]

if _TENSORRT_AVAILABLE:
    _logger.info("TensorRT adapter configured")
else:
    _logger.debug("TensorRT adapter not configured")
