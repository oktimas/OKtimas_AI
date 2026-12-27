"""LangGraph Swarm integration for OKTIMAS.

LangGraph Swarm (unverified) [327] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain-ai/langgraph-swarm-py

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGGRAPH_SWARM_URL',)
_LANGGRAPH_SWARM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGGRAPH_SWARM_ENDPOINT = _val
        break
_LANGGRAPH_SWARM_AVAILABLE = bool(_LANGGRAPH_SWARM_ENDPOINT)
_LANGGRAPH_SWARM_IMPORT_ERROR = None if _LANGGRAPH_SWARM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LangGraph Swarm adapter"
)


_logger = logging.getLogger("oktimas.langgraph_swarm")


def is_langgraph_swarm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGGRAPH_SWARM_AVAILABLE


def langgraph_swarm_memory_add(text: str, namespace: str = "langgraph_swarm") -> str:
    """Store a note in the OKTIMAS memory layer under the LangGraph Swarm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langgraph_swarm_memory_search(query: str, namespace: str = "langgraph_swarm", k: int = 3) -> list:
    """Search OKTIMAS memory for LangGraph Swarm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langgraph_swarm_get_info() -> dict:
    """Return LangGraph Swarm integration info for discovery/registry."""
    return {
        "name": "LangGraph Swarm",
        "repo": "https://github.com/langchain-ai/langgraph-swarm-py",
        "license": "unverified",
        "kind": "adapter",
        "available": _LANGGRAPH_SWARM_AVAILABLE,
        "load_error": _LANGGRAPH_SWARM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_langgraph_swarm_available",
            "langgraph_swarm_memory_add",
            "langgraph_swarm_memory_search",
        ],
    }


__all__ = [
    "is_langgraph_swarm_available",
    "langgraph_swarm_memory_add",
    "langgraph_swarm_memory_search",
    "langgraph_swarm_get_info",
]

if _LANGGRAPH_SWARM_AVAILABLE:
    _logger.info("LangGraph Swarm adapter configured")
else:
    _logger.debug("LangGraph Swarm adapter not configured")
