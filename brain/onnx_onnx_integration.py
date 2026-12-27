"""onnx integration for OKTIMAS.

onnx (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/onnx/onnx

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ONNX_ONNX_URL',)
_ONNX_ONNX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ONNX_ONNX_ENDPOINT = _val
        break
_ONNX_ONNX_AVAILABLE = bool(_ONNX_ONNX_ENDPOINT)
_ONNX_ONNX_IMPORT_ERROR = None if _ONNX_ONNX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the onnx adapter"
)


_logger = logging.getLogger("oktimas.onnx_onnx")


def is_onnx_onnx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ONNX_ONNX_AVAILABLE


def onnx_onnx_memory_add(text: str, namespace: str = "onnx_onnx") -> str:
    """Store a note in the OKTIMAS memory layer under the onnx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def onnx_onnx_memory_search(query: str, namespace: str = "onnx_onnx", k: int = 3) -> list:
    """Search OKTIMAS memory for onnx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def onnx_onnx_get_info() -> dict:
    """Return onnx integration info for discovery/registry."""
    return {
        "name": "onnx",
        "repo": "https://github.com/onnx/onnx",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ONNX_ONNX_AVAILABLE,
        "load_error": _ONNX_ONNX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_onnx_onnx_available",
            "onnx_onnx_memory_add",
            "onnx_onnx_memory_search",
        ],
    }


__all__ = [
    "is_onnx_onnx_available",
    "onnx_onnx_memory_add",
    "onnx_onnx_memory_search",
    "onnx_onnx_get_info",
]

if _ONNX_ONNX_AVAILABLE:
    _logger.info("onnx adapter configured")
else:
    _logger.debug("onnx adapter not configured")
