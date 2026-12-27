"""Roboflow Inference integration for OKTIMAS.

Roboflow Inference (unverified) [118] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/roboflow/inference

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROBOFLOW_INFERENCE_URL',)
_ROBOFLOW_INFERENCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROBOFLOW_INFERENCE_ENDPOINT = _val
        break
_ROBOFLOW_INFERENCE_AVAILABLE = bool(_ROBOFLOW_INFERENCE_ENDPOINT)
_ROBOFLOW_INFERENCE_IMPORT_ERROR = None if _ROBOFLOW_INFERENCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Roboflow Inference adapter"
)


_logger = logging.getLogger("oktimas.roboflow_inference")


def is_roboflow_inference_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROBOFLOW_INFERENCE_AVAILABLE


def roboflow_inference_memory_add(text: str, namespace: str = "roboflow_inference") -> str:
    """Store a note in the OKTIMAS memory layer under the Roboflow Inference namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def roboflow_inference_memory_search(query: str, namespace: str = "roboflow_inference", k: int = 3) -> list:
    """Search OKTIMAS memory for Roboflow Inference notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def roboflow_inference_get_info() -> dict:
    """Return Roboflow Inference integration info for discovery/registry."""
    return {
        "name": "Roboflow Inference",
        "repo": "https://github.com/roboflow/inference",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROBOFLOW_INFERENCE_AVAILABLE,
        "load_error": _ROBOFLOW_INFERENCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_roboflow_inference_available",
            "roboflow_inference_memory_add",
            "roboflow_inference_memory_search",
        ],
    }


__all__ = [
    "is_roboflow_inference_available",
    "roboflow_inference_memory_add",
    "roboflow_inference_memory_search",
    "roboflow_inference_get_info",
]

if _ROBOFLOW_INFERENCE_AVAILABLE:
    _logger.info("Roboflow Inference adapter configured")
else:
    _logger.debug("Roboflow Inference adapter not configured")
