"""Jetson Inference integration for OKTIMAS.

Jetson Inference (unverified) [552] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dusty-nv/jetson-inference

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JETSON_INFERENCE_URL',)
_JETSON_INFERENCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JETSON_INFERENCE_ENDPOINT = _val
        break
_JETSON_INFERENCE_AVAILABLE = bool(_JETSON_INFERENCE_ENDPOINT)
_JETSON_INFERENCE_IMPORT_ERROR = None if _JETSON_INFERENCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Jetson Inference adapter"
)


_logger = logging.getLogger("oktimas.jetson_inference")


def is_jetson_inference_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JETSON_INFERENCE_AVAILABLE


def jetson_inference_memory_add(text: str, namespace: str = "jetson_inference") -> str:
    """Store a note in the OKTIMAS memory layer under the Jetson Inference namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jetson_inference_memory_search(query: str, namespace: str = "jetson_inference", k: int = 3) -> list:
    """Search OKTIMAS memory for Jetson Inference notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jetson_inference_get_info() -> dict:
    """Return Jetson Inference integration info for discovery/registry."""
    return {
        "name": "Jetson Inference",
        "repo": "https://github.com/dusty-nv/jetson-inference",
        "license": "unverified",
        "kind": "adapter",
        "available": _JETSON_INFERENCE_AVAILABLE,
        "load_error": _JETSON_INFERENCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jetson_inference_available",
            "jetson_inference_memory_add",
            "jetson_inference_memory_search",
        ],
    }


__all__ = [
    "is_jetson_inference_available",
    "jetson_inference_memory_add",
    "jetson_inference_memory_search",
    "jetson_inference_get_info",
]

if _JETSON_INFERENCE_AVAILABLE:
    _logger.info("Jetson Inference adapter configured")
else:
    _logger.debug("Jetson Inference adapter not configured")
