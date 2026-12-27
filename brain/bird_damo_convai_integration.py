"""BIRD DAMO-ConvAI integration for OKTIMAS.

BIRD DAMO-ConvAI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alibabaresearch/damo-convai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BIRD_DAMO_CONVAI_URL',)
_BIRD_DAMO_CONVAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIRD_DAMO_CONVAI_ENDPOINT = _val
        break
_BIRD_DAMO_CONVAI_AVAILABLE = bool(_BIRD_DAMO_CONVAI_ENDPOINT)
_BIRD_DAMO_CONVAI_IMPORT_ERROR = None if _BIRD_DAMO_CONVAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BIRD DAMO-ConvAI adapter"
)


_logger = logging.getLogger("oktimas.bird_damo_convai")


def is_bird_damo_convai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIRD_DAMO_CONVAI_AVAILABLE


def bird_damo_convai_memory_add(text: str, namespace: str = "bird_damo_convai") -> str:
    """Store a note in the OKTIMAS memory layer under the BIRD DAMO-ConvAI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bird_damo_convai_memory_search(query: str, namespace: str = "bird_damo_convai", k: int = 3) -> list:
    """Search OKTIMAS memory for BIRD DAMO-ConvAI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bird_damo_convai_get_info() -> dict:
    """Return BIRD DAMO-ConvAI integration info for discovery/registry."""
    return {
        "name": "BIRD DAMO-ConvAI",
        "repo": "https://github.com/alibabaresearch/damo-convai",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIRD_DAMO_CONVAI_AVAILABLE,
        "load_error": _BIRD_DAMO_CONVAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bird_damo_convai_available",
            "bird_damo_convai_memory_add",
            "bird_damo_convai_memory_search",
        ],
    }


__all__ = [
    "is_bird_damo_convai_available",
    "bird_damo_convai_memory_add",
    "bird_damo_convai_memory_search",
    "bird_damo_convai_get_info",
]

if _BIRD_DAMO_CONVAI_AVAILABLE:
    _logger.info("BIRD DAMO-ConvAI adapter configured")
else:
    _logger.debug("BIRD DAMO-ConvAI adapter not configured")
