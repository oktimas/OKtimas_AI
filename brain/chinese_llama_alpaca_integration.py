"""Chinese-LLaMA-Alpaca integration for OKTIMAS.

Chinese-LLaMA-Alpaca (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ymcui/Chinese-LLaMA-Alpaca

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHINESE_LLAMA_ALPACA_URL',)
_CHINESE_LLAMA_ALPACA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHINESE_LLAMA_ALPACA_ENDPOINT = _val
        break
_CHINESE_LLAMA_ALPACA_AVAILABLE = bool(_CHINESE_LLAMA_ALPACA_ENDPOINT)
_CHINESE_LLAMA_ALPACA_IMPORT_ERROR = None if _CHINESE_LLAMA_ALPACA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Chinese-LLaMA-Alpaca adapter"
)


_logger = logging.getLogger("oktimas.chinese_llama_alpaca")


def is_chinese_llama_alpaca_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHINESE_LLAMA_ALPACA_AVAILABLE


def chinese_llama_alpaca_memory_add(text: str, namespace: str = "chinese_llama_alpaca") -> str:
    """Store a note in the OKTIMAS memory layer under the Chinese-LLaMA-Alpaca namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chinese_llama_alpaca_memory_search(query: str, namespace: str = "chinese_llama_alpaca", k: int = 3) -> list:
    """Search OKTIMAS memory for Chinese-LLaMA-Alpaca notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chinese_llama_alpaca_get_info() -> dict:
    """Return Chinese-LLaMA-Alpaca integration info for discovery/registry."""
    return {
        "name": "Chinese-LLaMA-Alpaca",
        "repo": "https://github.com/ymcui/Chinese-LLaMA-Alpaca",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHINESE_LLAMA_ALPACA_AVAILABLE,
        "load_error": _CHINESE_LLAMA_ALPACA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chinese_llama_alpaca_available",
            "chinese_llama_alpaca_memory_add",
            "chinese_llama_alpaca_memory_search",
        ],
    }


__all__ = [
    "is_chinese_llama_alpaca_available",
    "chinese_llama_alpaca_memory_add",
    "chinese_llama_alpaca_memory_search",
    "chinese_llama_alpaca_get_info",
]

if _CHINESE_LLAMA_ALPACA_AVAILABLE:
    _logger.info("Chinese-LLaMA-Alpaca adapter configured")
else:
    _logger.debug("Chinese-LLaMA-Alpaca adapter not configured")
