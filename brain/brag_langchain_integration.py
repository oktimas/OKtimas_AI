"""bRAG-LangChain integration for OKTIMAS.

bRAG-LangChain (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bragai/bRAG-langchain

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BRAG_LANGCHAIN_URL',)
_BRAG_LANGCHAIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BRAG_LANGCHAIN_ENDPOINT = _val
        break
_BRAG_LANGCHAIN_AVAILABLE = bool(_BRAG_LANGCHAIN_ENDPOINT)
_BRAG_LANGCHAIN_IMPORT_ERROR = None if _BRAG_LANGCHAIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bRAG-LangChain adapter"
)


_logger = logging.getLogger("oktimas.brag_langchain")


def is_brag_langchain_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BRAG_LANGCHAIN_AVAILABLE


def brag_langchain_memory_add(text: str, namespace: str = "brag_langchain") -> str:
    """Store a note in the OKTIMAS memory layer under the bRAG-LangChain namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def brag_langchain_memory_search(query: str, namespace: str = "brag_langchain", k: int = 3) -> list:
    """Search OKTIMAS memory for bRAG-LangChain notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def brag_langchain_get_info() -> dict:
    """Return bRAG-LangChain integration info for discovery/registry."""
    return {
        "name": "bRAG-LangChain",
        "repo": "https://github.com/bragai/bRAG-langchain",
        "license": "unverified",
        "kind": "adapter",
        "available": _BRAG_LANGCHAIN_AVAILABLE,
        "load_error": _BRAG_LANGCHAIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_brag_langchain_available",
            "brag_langchain_memory_add",
            "brag_langchain_memory_search",
        ],
    }


__all__ = [
    "is_brag_langchain_available",
    "brag_langchain_memory_add",
    "brag_langchain_memory_search",
    "brag_langchain_get_info",
]

if _BRAG_LANGCHAIN_AVAILABLE:
    _logger.info("bRAG-LangChain adapter configured")
else:
    _logger.debug("bRAG-LangChain adapter not configured")
