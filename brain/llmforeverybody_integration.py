"""LLMForEverybody integration for OKTIMAS.

LLMForEverybody (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/luhengshiwo/llmforeverybody

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLMFOREVERYBODY_URL',)
_LLMFOREVERYBODY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLMFOREVERYBODY_ENDPOINT = _val
        break
_LLMFOREVERYBODY_AVAILABLE = bool(_LLMFOREVERYBODY_ENDPOINT)
_LLMFOREVERYBODY_IMPORT_ERROR = None if _LLMFOREVERYBODY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LLMForEverybody adapter"
)


_logger = logging.getLogger("oktimas.llmforeverybody")


def is_llmforeverybody_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLMFOREVERYBODY_AVAILABLE


def llmforeverybody_memory_add(text: str, namespace: str = "llmforeverybody") -> str:
    """Store a note in the OKTIMAS memory layer under the LLMForEverybody namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llmforeverybody_memory_search(query: str, namespace: str = "llmforeverybody", k: int = 3) -> list:
    """Search OKTIMAS memory for LLMForEverybody notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llmforeverybody_get_info() -> dict:
    """Return LLMForEverybody integration info for discovery/registry."""
    return {
        "name": "LLMForEverybody",
        "repo": "https://github.com/luhengshiwo/llmforeverybody",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLMFOREVERYBODY_AVAILABLE,
        "load_error": _LLMFOREVERYBODY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llmforeverybody_available",
            "llmforeverybody_memory_add",
            "llmforeverybody_memory_search",
        ],
    }


__all__ = [
    "is_llmforeverybody_available",
    "llmforeverybody_memory_add",
    "llmforeverybody_memory_search",
    "llmforeverybody_get_info",
]

if _LLMFOREVERYBODY_AVAILABLE:
    _logger.info("LLMForEverybody adapter configured")
else:
    _logger.debug("LLMForEverybody adapter not configured")
