"""NVIDIA-Merlin/Transformers4Rec integration for OKTIMAS.

NVIDIA-Merlin/Transformers4Rec (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nvidia-merlin/transformers4rec

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NVIDIA_MERLIN_TRANSFORMERS4REC_URL',)
_NVIDIA_MERLIN_TRANSFORMERS4REC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NVIDIA_MERLIN_TRANSFORMERS4REC_ENDPOINT = _val
        break
_NVIDIA_MERLIN_TRANSFORMERS4REC_AVAILABLE = bool(_NVIDIA_MERLIN_TRANSFORMERS4REC_ENDPOINT)
_NVIDIA_MERLIN_TRANSFORMERS4REC_IMPORT_ERROR = None if _NVIDIA_MERLIN_TRANSFORMERS4REC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NVIDIA-Merlin/Transformers4Rec adapter"
)


_logger = logging.getLogger("oktimas.nvidia_merlin_transformers4rec")


def is_nvidia_merlin_transformers4rec_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NVIDIA_MERLIN_TRANSFORMERS4REC_AVAILABLE


def nvidia_merlin_transformers4rec_memory_add(text: str, namespace: str = "nvidia_merlin_transformers4rec") -> str:
    """Store a note in the OKTIMAS memory layer under the NVIDIA-Merlin/Transformers4Rec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nvidia_merlin_transformers4rec_memory_search(query: str, namespace: str = "nvidia_merlin_transformers4rec", k: int = 3) -> list:
    """Search OKTIMAS memory for NVIDIA-Merlin/Transformers4Rec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nvidia_merlin_transformers4rec_get_info() -> dict:
    """Return NVIDIA-Merlin/Transformers4Rec integration info for discovery/registry."""
    return {
        "name": "NVIDIA-Merlin/Transformers4Rec",
        "repo": "https://github.com/nvidia-merlin/transformers4rec",
        "license": "unverified",
        "kind": "adapter",
        "available": _NVIDIA_MERLIN_TRANSFORMERS4REC_AVAILABLE,
        "load_error": _NVIDIA_MERLIN_TRANSFORMERS4REC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nvidia_merlin_transformers4rec_available",
            "nvidia_merlin_transformers4rec_memory_add",
            "nvidia_merlin_transformers4rec_memory_search",
        ],
    }


__all__ = [
    "is_nvidia_merlin_transformers4rec_available",
    "nvidia_merlin_transformers4rec_memory_add",
    "nvidia_merlin_transformers4rec_memory_search",
    "nvidia_merlin_transformers4rec_get_info",
]

if _NVIDIA_MERLIN_TRANSFORMERS4REC_AVAILABLE:
    _logger.info("NVIDIA-Merlin/Transformers4Rec adapter configured")
else:
    _logger.debug("NVIDIA-Merlin/Transformers4Rec adapter not configured")
