"""LangGraph CodeAct integration for OKTIMAS.

LangGraph CodeAct (unverified) [328] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain-ai/langgraph-codeact

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGGRAPH_CODEACT_URL',)
_LANGGRAPH_CODEACT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGGRAPH_CODEACT_ENDPOINT = _val
        break
_LANGGRAPH_CODEACT_AVAILABLE = bool(_LANGGRAPH_CODEACT_ENDPOINT)
_LANGGRAPH_CODEACT_IMPORT_ERROR = None if _LANGGRAPH_CODEACT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LangGraph CodeAct adapter"
)


_logger = logging.getLogger("oktimas.langgraph_codeact")


def is_langgraph_codeact_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGGRAPH_CODEACT_AVAILABLE


def langgraph_codeact_memory_add(text: str, namespace: str = "langgraph_codeact") -> str:
    """Store a note in the OKTIMAS memory layer under the LangGraph CodeAct namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langgraph_codeact_memory_search(query: str, namespace: str = "langgraph_codeact", k: int = 3) -> list:
    """Search OKTIMAS memory for LangGraph CodeAct notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langgraph_codeact_get_info() -> dict:
    """Return LangGraph CodeAct integration info for discovery/registry."""
    return {
        "name": "LangGraph CodeAct",
        "repo": "https://github.com/langchain-ai/langgraph-codeact",
        "license": "unverified",
        "kind": "adapter",
        "available": _LANGGRAPH_CODEACT_AVAILABLE,
        "load_error": _LANGGRAPH_CODEACT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_langgraph_codeact_available",
            "langgraph_codeact_memory_add",
            "langgraph_codeact_memory_search",
        ],
    }


__all__ = [
    "is_langgraph_codeact_available",
    "langgraph_codeact_memory_add",
    "langgraph_codeact_memory_search",
    "langgraph_codeact_get_info",
]

if _LANGGRAPH_CODEACT_AVAILABLE:
    _logger.info("LangGraph CodeAct adapter configured")
else:
    _logger.debug("LangGraph CodeAct adapter not configured")
