"""PaddleDetection integration for OKTIMAS.

PaddleDetection (unverified) [176] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PaddlePaddle/PaddleDetection

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PADDLEDETECTION_URL',)
_PADDLEDETECTION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PADDLEDETECTION_ENDPOINT = _val
        break
_PADDLEDETECTION_AVAILABLE = bool(_PADDLEDETECTION_ENDPOINT)
_PADDLEDETECTION_IMPORT_ERROR = None if _PADDLEDETECTION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PaddleDetection adapter"
)


_logger = logging.getLogger("oktimas.paddledetection")


def is_paddledetection_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PADDLEDETECTION_AVAILABLE


def paddledetection_memory_add(text: str, namespace: str = "paddledetection") -> str:
    """Store a note in the OKTIMAS memory layer under the PaddleDetection namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paddledetection_memory_search(query: str, namespace: str = "paddledetection", k: int = 3) -> list:
    """Search OKTIMAS memory for PaddleDetection notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paddledetection_get_info() -> dict:
    """Return PaddleDetection integration info for discovery/registry."""
    return {
        "name": "PaddleDetection",
        "repo": "https://github.com/PaddlePaddle/PaddleDetection",
        "license": "unverified",
        "kind": "adapter",
        "available": _PADDLEDETECTION_AVAILABLE,
        "load_error": _PADDLEDETECTION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_paddledetection_available",
            "paddledetection_memory_add",
            "paddledetection_memory_search",
        ],
    }


__all__ = [
    "is_paddledetection_available",
    "paddledetection_memory_add",
    "paddledetection_memory_search",
    "paddledetection_get_info",
]

if _PADDLEDETECTION_AVAILABLE:
    _logger.info("PaddleDetection adapter configured")
else:
    _logger.debug("PaddleDetection adapter not configured")
