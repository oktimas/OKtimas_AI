"""Llama-Chinese integration for OKTIMAS.

Llama-Chinese (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/llamachinese/llama-chinese

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLAMA_CHINESE_URL',)
_LLAMA_CHINESE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLAMA_CHINESE_ENDPOINT = _val
        break
_LLAMA_CHINESE_AVAILABLE = bool(_LLAMA_CHINESE_ENDPOINT)
_LLAMA_CHINESE_IMPORT_ERROR = None if _LLAMA_CHINESE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Llama-Chinese adapter"
)


_logger = logging.getLogger("oktimas.llama_chinese")


def is_llama_chinese_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLAMA_CHINESE_AVAILABLE


def llama_chinese_memory_add(text: str, namespace: str = "llama_chinese") -> str:
    """Store a note in the OKTIMAS memory layer under the Llama-Chinese namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llama_chinese_memory_search(query: str, namespace: str = "llama_chinese", k: int = 3) -> list:
    """Search OKTIMAS memory for Llama-Chinese notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llama_chinese_get_info() -> dict:
    """Return Llama-Chinese integration info for discovery/registry."""
    return {
        "name": "Llama-Chinese",
        "repo": "https://github.com/llamachinese/llama-chinese",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLAMA_CHINESE_AVAILABLE,
        "load_error": _LLAMA_CHINESE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llama_chinese_available",
            "llama_chinese_memory_add",
            "llama_chinese_memory_search",
        ],
    }


__all__ = [
    "is_llama_chinese_available",
    "llama_chinese_memory_add",
    "llama_chinese_memory_search",
    "llama_chinese_get_info",
]

if _LLAMA_CHINESE_AVAILABLE:
    _logger.info("Llama-Chinese adapter configured")
else:
    _logger.debug("Llama-Chinese adapter not configured")
