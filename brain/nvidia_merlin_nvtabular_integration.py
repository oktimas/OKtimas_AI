"""NVIDIA-Merlin/NVTabular integration for OKTIMAS.

NVIDIA-Merlin/NVTabular (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nvidia-merlin/nvtabular

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NVIDIA_MERLIN_NVTABULAR_URL',)
_NVIDIA_MERLIN_NVTABULAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NVIDIA_MERLIN_NVTABULAR_ENDPOINT = _val
        break
_NVIDIA_MERLIN_NVTABULAR_AVAILABLE = bool(_NVIDIA_MERLIN_NVTABULAR_ENDPOINT)
_NVIDIA_MERLIN_NVTABULAR_IMPORT_ERROR = None if _NVIDIA_MERLIN_NVTABULAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NVIDIA-Merlin/NVTabular adapter"
)


_logger = logging.getLogger("oktimas.nvidia_merlin_nvtabular")


def is_nvidia_merlin_nvtabular_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NVIDIA_MERLIN_NVTABULAR_AVAILABLE


def nvidia_merlin_nvtabular_memory_add(text: str, namespace: str = "nvidia_merlin_nvtabular") -> str:
    """Store a note in the OKTIMAS memory layer under the NVIDIA-Merlin/NVTabular namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nvidia_merlin_nvtabular_memory_search(query: str, namespace: str = "nvidia_merlin_nvtabular", k: int = 3) -> list:
    """Search OKTIMAS memory for NVIDIA-Merlin/NVTabular notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nvidia_merlin_nvtabular_get_info() -> dict:
    """Return NVIDIA-Merlin/NVTabular integration info for discovery/registry."""
    return {
        "name": "NVIDIA-Merlin/NVTabular",
        "repo": "https://github.com/nvidia-merlin/nvtabular",
        "license": "unverified",
        "kind": "adapter",
        "available": _NVIDIA_MERLIN_NVTABULAR_AVAILABLE,
        "load_error": _NVIDIA_MERLIN_NVTABULAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nvidia_merlin_nvtabular_available",
            "nvidia_merlin_nvtabular_memory_add",
            "nvidia_merlin_nvtabular_memory_search",
        ],
    }


__all__ = [
    "is_nvidia_merlin_nvtabular_available",
    "nvidia_merlin_nvtabular_memory_add",
    "nvidia_merlin_nvtabular_memory_search",
    "nvidia_merlin_nvtabular_get_info",
]

if _NVIDIA_MERLIN_NVTABULAR_AVAILABLE:
    _logger.info("NVIDIA-Merlin/NVTabular adapter configured")
else:
    _logger.debug("NVIDIA-Merlin/NVTabular adapter not configured")
