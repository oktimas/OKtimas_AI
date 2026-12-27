"""LLaVA integration for OKTIMAS.

LLaVA (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/haotian-liu/llava

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HAOTIAN_LIU_LLAVA_URL',)
_HAOTIAN_LIU_LLAVA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HAOTIAN_LIU_LLAVA_ENDPOINT = _val
        break
_HAOTIAN_LIU_LLAVA_AVAILABLE = bool(_HAOTIAN_LIU_LLAVA_ENDPOINT)
_HAOTIAN_LIU_LLAVA_IMPORT_ERROR = None if _HAOTIAN_LIU_LLAVA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LLaVA adapter"
)


_logger = logging.getLogger("oktimas.haotian_liu_llava")


def is_haotian_liu_llava_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HAOTIAN_LIU_LLAVA_AVAILABLE


def haotian_liu_llava_memory_add(text: str, namespace: str = "haotian_liu_llava") -> str:
    """Store a note in the OKTIMAS memory layer under the LLaVA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def haotian_liu_llava_memory_search(query: str, namespace: str = "haotian_liu_llava", k: int = 3) -> list:
    """Search OKTIMAS memory for LLaVA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def haotian_liu_llava_get_info() -> dict:
    """Return LLaVA integration info for discovery/registry."""
    return {
        "name": "LLaVA",
        "repo": "https://github.com/haotian-liu/llava",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _HAOTIAN_LIU_LLAVA_AVAILABLE,
        "load_error": _HAOTIAN_LIU_LLAVA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_haotian_liu_llava_available",
            "haotian_liu_llava_memory_add",
            "haotian_liu_llava_memory_search",
        ],
    }


__all__ = [
    "is_haotian_liu_llava_available",
    "haotian_liu_llava_memory_add",
    "haotian_liu_llava_memory_search",
    "haotian_liu_llava_get_info",
]

if _HAOTIAN_LIU_LLAVA_AVAILABLE:
    _logger.info("LLaVA adapter configured")
else:
    _logger.debug("LLaVA adapter not configured")
