"""LangChain.js integration for OKTIMAS.

LangChain.js (MIT) [B49] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain-ai/langchainjs

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGCHAIN_JS_DIR',)
_LANGCHAIN_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGCHAIN_JS_ENDPOINT = _val
        break
_LANGCHAIN_JS_AVAILABLE = bool(_LANGCHAIN_JS_ENDPOINT)
_LANGCHAIN_JS_IMPORT_ERROR = None if _LANGCHAIN_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LangChain.js adapter"
)


_logger = logging.getLogger("oktimas.langchain_js")


def is_langchain_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGCHAIN_JS_AVAILABLE


def langchain_js_memory_add(text: str, namespace: str = "langchain_js") -> str:
    """Store a note in the OKTIMAS memory layer under the LangChain.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langchain_js_memory_search(query: str, namespace: str = "langchain_js", k: int = 3) -> list:
    """Search OKTIMAS memory for LangChain.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langchain_js_get_info() -> dict:
    """Return LangChain.js integration info for discovery/registry."""
    return {
        "name": "LangChain.js",
        "repo": "https://github.com/langchain-ai/langchainjs",
        "license": "MIT",
        "kind": "adapter",
        "available": _LANGCHAIN_JS_AVAILABLE,
        "load_error": _LANGCHAIN_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_langchain_js_available",
            "langchain_js_memory_add",
            "langchain_js_memory_search",
        ],
    }


__all__ = [
    "is_langchain_js_available",
    "langchain_js_memory_add",
    "langchain_js_memory_search",
    "langchain_js_get_info",
]

if _LANGCHAIN_JS_AVAILABLE:
    _logger.info("LangChain.js adapter configured")
else:
    _logger.debug("LangChain.js adapter not configured")
