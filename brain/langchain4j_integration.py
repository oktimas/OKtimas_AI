"""LangChain4j integration for OKTIMAS.

LangChain4j (unverified) [291] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain4j/langchain4j

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGCHAIN4J_URL',)
_LANGCHAIN4J_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGCHAIN4J_ENDPOINT = _val
        break
_LANGCHAIN4J_AVAILABLE = bool(_LANGCHAIN4J_ENDPOINT)
_LANGCHAIN4J_IMPORT_ERROR = None if _LANGCHAIN4J_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LangChain4j adapter"
)


_logger = logging.getLogger("oktimas.langchain4j")


def is_langchain4j_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGCHAIN4J_AVAILABLE


def langchain4j_memory_add(text: str, namespace: str = "langchain4j") -> str:
    """Store a note in the OKTIMAS memory layer under the LangChain4j namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langchain4j_memory_search(query: str, namespace: str = "langchain4j", k: int = 3) -> list:
    """Search OKTIMAS memory for LangChain4j notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langchain4j_get_info() -> dict:
    """Return LangChain4j integration info for discovery/registry."""
    return {
        "name": "LangChain4j",
        "repo": "https://github.com/langchain4j/langchain4j",
        "license": "unverified",
        "kind": "adapter",
        "available": _LANGCHAIN4J_AVAILABLE,
        "load_error": _LANGCHAIN4J_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_langchain4j_available",
            "langchain4j_memory_add",
            "langchain4j_memory_search",
        ],
    }


__all__ = [
    "is_langchain4j_available",
    "langchain4j_memory_add",
    "langchain4j_memory_search",
    "langchain4j_get_info",
]

if _LANGCHAIN4J_AVAILABLE:
    _logger.info("LangChain4j adapter configured")
else:
    _logger.debug("LangChain4j adapter not configured")
