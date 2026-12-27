"""NVIDIA GPU Operator integration for OKTIMAS.

NVIDIA GPU Operator (unverified) [355] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA/gpu-operator

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NVIDIA_GPU_OPERATOR_URL',)
_NVIDIA_GPU_OPERATOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NVIDIA_GPU_OPERATOR_ENDPOINT = _val
        break
_NVIDIA_GPU_OPERATOR_AVAILABLE = bool(_NVIDIA_GPU_OPERATOR_ENDPOINT)
_NVIDIA_GPU_OPERATOR_IMPORT_ERROR = None if _NVIDIA_GPU_OPERATOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NVIDIA GPU Operator adapter"
)


_logger = logging.getLogger("oktimas.nvidia_gpu_operator")


def is_nvidia_gpu_operator_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NVIDIA_GPU_OPERATOR_AVAILABLE


def nvidia_gpu_operator_memory_add(text: str, namespace: str = "nvidia_gpu_operator") -> str:
    """Store a note in the OKTIMAS memory layer under the NVIDIA GPU Operator namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nvidia_gpu_operator_memory_search(query: str, namespace: str = "nvidia_gpu_operator", k: int = 3) -> list:
    """Search OKTIMAS memory for NVIDIA GPU Operator notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nvidia_gpu_operator_get_info() -> dict:
    """Return NVIDIA GPU Operator integration info for discovery/registry."""
    return {
        "name": "NVIDIA GPU Operator",
        "repo": "https://github.com/NVIDIA/gpu-operator",
        "license": "unverified",
        "kind": "adapter",
        "available": _NVIDIA_GPU_OPERATOR_AVAILABLE,
        "load_error": _NVIDIA_GPU_OPERATOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nvidia_gpu_operator_available",
            "nvidia_gpu_operator_memory_add",
            "nvidia_gpu_operator_memory_search",
        ],
    }


__all__ = [
    "is_nvidia_gpu_operator_available",
    "nvidia_gpu_operator_memory_add",
    "nvidia_gpu_operator_memory_search",
    "nvidia_gpu_operator_get_info",
]

if _NVIDIA_GPU_OPERATOR_AVAILABLE:
    _logger.info("NVIDIA GPU Operator adapter configured")
else:
    _logger.debug("NVIDIA GPU Operator adapter not configured")
