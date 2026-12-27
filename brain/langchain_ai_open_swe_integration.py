"""open-swe integration for OKTIMAS.

open-swe (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain-ai/open-swe

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGCHAIN_AI_OPEN_SWE_URL',)
_LANGCHAIN_AI_OPEN_SWE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGCHAIN_AI_OPEN_SWE_ENDPOINT = _val
        break
_LANGCHAIN_AI_OPEN_SWE_AVAILABLE = bool(_LANGCHAIN_AI_OPEN_SWE_ENDPOINT)
_LANGCHAIN_AI_OPEN_SWE_IMPORT_ERROR = None if _LANGCHAIN_AI_OPEN_SWE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the open-swe adapter"
)


_logger = logging.getLogger("oktimas.langchain_ai_open_swe")


def is_langchain_ai_open_swe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGCHAIN_AI_OPEN_SWE_AVAILABLE


def langchain_ai_open_swe_memory_add(text: str, namespace: str = "langchain_ai_open_swe") -> str:
    """Store a note in the OKTIMAS memory layer under the open-swe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langchain_ai_open_swe_memory_search(query: str, namespace: str = "langchain_ai_open_swe", k: int = 3) -> list:
    """Search OKTIMAS memory for open-swe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langchain_ai_open_swe_get_info() -> dict:
    """Return open-swe integration info for discovery/registry."""
    return {
        "name": "open-swe",
        "repo": "https://github.com/langchain-ai/open-swe",
        "license": "MIT",
        "kind": "adapter",
        "available": _LANGCHAIN_AI_OPEN_SWE_AVAILABLE,
        "load_error": _LANGCHAIN_AI_OPEN_SWE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_langchain_ai_open_swe_available",
            "langchain_ai_open_swe_memory_add",
            "langchain_ai_open_swe_memory_search",
        ],
    }


__all__ = [
    "is_langchain_ai_open_swe_available",
    "langchain_ai_open_swe_memory_add",
    "langchain_ai_open_swe_memory_search",
    "langchain_ai_open_swe_get_info",
]

if _LANGCHAIN_AI_OPEN_SWE_AVAILABLE:
    _logger.info("open-swe adapter configured")
else:
    _logger.debug("open-swe adapter not configured")
