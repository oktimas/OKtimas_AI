"""pytorch-lightning integration for OKTIMAS.

pytorch-lightning (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lightning-ai/pytorch-lightning

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIGHTNING_AI_PYTORCH_LIGHTNING_URL',)
_LIGHTNING_AI_PYTORCH_LIGHTNING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIGHTNING_AI_PYTORCH_LIGHTNING_ENDPOINT = _val
        break
_LIGHTNING_AI_PYTORCH_LIGHTNING_AVAILABLE = bool(_LIGHTNING_AI_PYTORCH_LIGHTNING_ENDPOINT)
_LIGHTNING_AI_PYTORCH_LIGHTNING_IMPORT_ERROR = None if _LIGHTNING_AI_PYTORCH_LIGHTNING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pytorch-lightning adapter"
)


_logger = logging.getLogger("oktimas.lightning_ai_pytorch_lightning")


def is_lightning_ai_pytorch_lightning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIGHTNING_AI_PYTORCH_LIGHTNING_AVAILABLE


def lightning_ai_pytorch_lightning_memory_add(text: str, namespace: str = "lightning_ai_pytorch_lightning") -> str:
    """Store a note in the OKTIMAS memory layer under the pytorch-lightning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lightning_ai_pytorch_lightning_memory_search(query: str, namespace: str = "lightning_ai_pytorch_lightning", k: int = 3) -> list:
    """Search OKTIMAS memory for pytorch-lightning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lightning_ai_pytorch_lightning_get_info() -> dict:
    """Return pytorch-lightning integration info for discovery/registry."""
    return {
        "name": "pytorch-lightning",
        "repo": "https://github.com/lightning-ai/pytorch-lightning",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _LIGHTNING_AI_PYTORCH_LIGHTNING_AVAILABLE,
        "load_error": _LIGHTNING_AI_PYTORCH_LIGHTNING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lightning_ai_pytorch_lightning_available",
            "lightning_ai_pytorch_lightning_memory_add",
            "lightning_ai_pytorch_lightning_memory_search",
        ],
    }


__all__ = [
    "is_lightning_ai_pytorch_lightning_available",
    "lightning_ai_pytorch_lightning_memory_add",
    "lightning_ai_pytorch_lightning_memory_search",
    "lightning_ai_pytorch_lightning_get_info",
]

if _LIGHTNING_AI_PYTORCH_LIGHTNING_AVAILABLE:
    _logger.info("pytorch-lightning adapter configured")
else:
    _logger.debug("pytorch-lightning adapter not configured")
