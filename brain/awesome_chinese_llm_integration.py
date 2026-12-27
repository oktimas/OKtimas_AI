"""Awesome-Chinese-LLM integration for OKTIMAS.

Awesome-Chinese-LLM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AiHubCN/Awesome-Chinese-LLM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_CHINESE_LLM_URL',)
_AWESOME_CHINESE_LLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_CHINESE_LLM_ENDPOINT = _val
        break
_AWESOME_CHINESE_LLM_AVAILABLE = bool(_AWESOME_CHINESE_LLM_ENDPOINT)
_AWESOME_CHINESE_LLM_IMPORT_ERROR = None if _AWESOME_CHINESE_LLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Awesome-Chinese-LLM adapter"
)


_logger = logging.getLogger("oktimas.awesome_chinese_llm")


def is_awesome_chinese_llm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_CHINESE_LLM_AVAILABLE


def awesome_chinese_llm_memory_add(text: str, namespace: str = "awesome_chinese_llm") -> str:
    """Store a note in the OKTIMAS memory layer under the Awesome-Chinese-LLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_chinese_llm_memory_search(query: str, namespace: str = "awesome_chinese_llm", k: int = 3) -> list:
    """Search OKTIMAS memory for Awesome-Chinese-LLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_chinese_llm_get_info() -> dict:
    """Return Awesome-Chinese-LLM integration info for discovery/registry."""
    return {
        "name": "Awesome-Chinese-LLM",
        "repo": "https://github.com/AiHubCN/Awesome-Chinese-LLM",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_CHINESE_LLM_AVAILABLE,
        "load_error": _AWESOME_CHINESE_LLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_chinese_llm_available",
            "awesome_chinese_llm_memory_add",
            "awesome_chinese_llm_memory_search",
        ],
    }


__all__ = [
    "is_awesome_chinese_llm_available",
    "awesome_chinese_llm_memory_add",
    "awesome_chinese_llm_memory_search",
    "awesome_chinese_llm_get_info",
]

if _AWESOME_CHINESE_LLM_AVAILABLE:
    _logger.info("Awesome-Chinese-LLM adapter configured")
else:
    _logger.debug("Awesome-Chinese-LLM adapter not configured")
