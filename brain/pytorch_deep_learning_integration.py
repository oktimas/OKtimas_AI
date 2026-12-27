"""pytorch-deep-learning integration for OKTIMAS.

pytorch-deep-learning (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mrdbourke/pytorch-deep-learning

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYTORCH_DEEP_LEARNING_URL',)
_PYTORCH_DEEP_LEARNING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYTORCH_DEEP_LEARNING_ENDPOINT = _val
        break
_PYTORCH_DEEP_LEARNING_AVAILABLE = bool(_PYTORCH_DEEP_LEARNING_ENDPOINT)
_PYTORCH_DEEP_LEARNING_IMPORT_ERROR = None if _PYTORCH_DEEP_LEARNING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pytorch-deep-learning adapter"
)


_logger = logging.getLogger("oktimas.pytorch_deep_learning")


def is_pytorch_deep_learning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYTORCH_DEEP_LEARNING_AVAILABLE


def pytorch_deep_learning_memory_add(text: str, namespace: str = "pytorch_deep_learning") -> str:
    """Store a note in the OKTIMAS memory layer under the pytorch-deep-learning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pytorch_deep_learning_memory_search(query: str, namespace: str = "pytorch_deep_learning", k: int = 3) -> list:
    """Search OKTIMAS memory for pytorch-deep-learning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pytorch_deep_learning_get_info() -> dict:
    """Return pytorch-deep-learning integration info for discovery/registry."""
    return {
        "name": "pytorch-deep-learning",
        "repo": "https://github.com/mrdbourke/pytorch-deep-learning",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYTORCH_DEEP_LEARNING_AVAILABLE,
        "load_error": _PYTORCH_DEEP_LEARNING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pytorch_deep_learning_available",
            "pytorch_deep_learning_memory_add",
            "pytorch_deep_learning_memory_search",
        ],
    }


__all__ = [
    "is_pytorch_deep_learning_available",
    "pytorch_deep_learning_memory_add",
    "pytorch_deep_learning_memory_search",
    "pytorch_deep_learning_get_info",
]

if _PYTORCH_DEEP_LEARNING_AVAILABLE:
    _logger.info("pytorch-deep-learning adapter configured")
else:
    _logger.debug("pytorch-deep-learning adapter not configured")
