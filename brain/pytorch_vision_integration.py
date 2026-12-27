"""vision integration for OKTIMAS.

vision (license BSD-3-Clause) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pytorch/vision

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYTORCH_VISION_URL',)
_PYTORCH_VISION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYTORCH_VISION_ENDPOINT = _val
        break
_PYTORCH_VISION_AVAILABLE = bool(_PYTORCH_VISION_ENDPOINT)
_PYTORCH_VISION_IMPORT_ERROR = None if _PYTORCH_VISION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vision adapter"
)


_logger = logging.getLogger("oktimas.pytorch_vision")


def is_pytorch_vision_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYTORCH_VISION_AVAILABLE


def pytorch_vision_memory_add(text: str, namespace: str = "pytorch_vision") -> str:
    """Store a note in the OKTIMAS memory layer under the vision namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pytorch_vision_memory_search(query: str, namespace: str = "pytorch_vision", k: int = 3) -> list:
    """Search OKTIMAS memory for vision notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pytorch_vision_get_info() -> dict:
    """Return vision integration info for discovery/registry."""
    return {
        "name": "vision",
        "repo": "https://github.com/pytorch/vision",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _PYTORCH_VISION_AVAILABLE,
        "load_error": _PYTORCH_VISION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pytorch_vision_available",
            "pytorch_vision_memory_add",
            "pytorch_vision_memory_search",
        ],
    }


__all__ = [
    "is_pytorch_vision_available",
    "pytorch_vision_memory_add",
    "pytorch_vision_memory_search",
    "pytorch_vision_get_info",
]

if _PYTORCH_VISION_AVAILABLE:
    _logger.info("vision adapter configured")
else:
    _logger.debug("vision adapter not configured")
