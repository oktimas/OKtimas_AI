"""LangGraph.js integration for OKTIMAS.

LangGraph.js (MIT) [B50] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain-ai/langgraphjs

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGGRAPH_JS_DIR',)
_LANGGRAPH_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGGRAPH_JS_ENDPOINT = _val
        break
_LANGGRAPH_JS_AVAILABLE = bool(_LANGGRAPH_JS_ENDPOINT)
_LANGGRAPH_JS_IMPORT_ERROR = None if _LANGGRAPH_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LangGraph.js adapter"
)


_logger = logging.getLogger("oktimas.langgraph_js")


def is_langgraph_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGGRAPH_JS_AVAILABLE


def langgraph_js_memory_add(text: str, namespace: str = "langgraph_js") -> str:
    """Store a note in the OKTIMAS memory layer under the LangGraph.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langgraph_js_memory_search(query: str, namespace: str = "langgraph_js", k: int = 3) -> list:
    """Search OKTIMAS memory for LangGraph.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langgraph_js_get_info() -> dict:
    """Return LangGraph.js integration info for discovery/registry."""
    return {
        "name": "LangGraph.js",
        "repo": "https://github.com/langchain-ai/langgraphjs",
        "license": "MIT",
        "kind": "adapter",
        "available": _LANGGRAPH_JS_AVAILABLE,
        "load_error": _LANGGRAPH_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_langgraph_js_available",
            "langgraph_js_memory_add",
            "langgraph_js_memory_search",
        ],
    }


__all__ = [
    "is_langgraph_js_available",
    "langgraph_js_memory_add",
    "langgraph_js_memory_search",
    "langgraph_js_get_info",
]

if _LANGGRAPH_JS_AVAILABLE:
    _logger.info("LangGraph.js adapter configured")
else:
    _logger.debug("LangGraph.js adapter not configured")
