"""Gemma PyTorch integration for OKTIMAS.

Gemma PyTorch (Gemma) [B154] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google/gemma_pytorch

License: Gemma. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GEMMA_DIR',)
_GEMMA_PYTORCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GEMMA_PYTORCH_ENDPOINT = _val
        break
_GEMMA_PYTORCH_AVAILABLE = bool(_GEMMA_PYTORCH_ENDPOINT)
_GEMMA_PYTORCH_IMPORT_ERROR = None if _GEMMA_PYTORCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Gemma PyTorch adapter"
)


_logger = logging.getLogger("oktimas.gemma_pytorch")


def is_gemma_pytorch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GEMMA_PYTORCH_AVAILABLE


def gemma_pytorch_memory_add(text: str, namespace: str = "gemma_pytorch") -> str:
    """Store a note in the OKTIMAS memory layer under the Gemma PyTorch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gemma_pytorch_memory_search(query: str, namespace: str = "gemma_pytorch", k: int = 3) -> list:
    """Search OKTIMAS memory for Gemma PyTorch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gemma_pytorch_get_info() -> dict:
    """Return Gemma PyTorch integration info for discovery/registry."""
    return {
        "name": "Gemma PyTorch",
        "repo": "https://github.com/google/gemma_pytorch",
        "license": "Gemma",
        "kind": "adapter",
        "available": _GEMMA_PYTORCH_AVAILABLE,
        "load_error": _GEMMA_PYTORCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gemma_pytorch_available",
            "gemma_pytorch_memory_add",
            "gemma_pytorch_memory_search",
        ],
    }


__all__ = [
    "is_gemma_pytorch_available",
    "gemma_pytorch_memory_add",
    "gemma_pytorch_memory_search",
    "gemma_pytorch_get_info",
]

if _GEMMA_PYTORCH_AVAILABLE:
    _logger.info("Gemma PyTorch adapter configured")
else:
    _logger.debug("Gemma PyTorch adapter not configured")
