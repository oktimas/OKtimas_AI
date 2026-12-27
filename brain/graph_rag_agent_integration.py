"""graph-rag-agent integration for OKTIMAS.

graph-rag-agent (MIT) [122] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/1517005260/graph-rag-agent

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRAPH_RAG_AGENT_URL',)
_GRAPH_RAG_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRAPH_RAG_AGENT_ENDPOINT = _val
        break
_GRAPH_RAG_AGENT_AVAILABLE = bool(_GRAPH_RAG_AGENT_ENDPOINT)
_GRAPH_RAG_AGENT_IMPORT_ERROR = None if _GRAPH_RAG_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the graph-rag-agent adapter"
)


_logger = logging.getLogger("oktimas.graph_rag_agent")


def is_graph_rag_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRAPH_RAG_AGENT_AVAILABLE


def graph_rag_agent_memory_add(text: str, namespace: str = "graph_rag_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the graph-rag-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def graph_rag_agent_memory_search(query: str, namespace: str = "graph_rag_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for graph-rag-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def graph_rag_agent_get_info() -> dict:
    """Return graph-rag-agent integration info for discovery/registry."""
    return {
        "name": "graph-rag-agent",
        "repo": "https://github.com/1517005260/graph-rag-agent",
        "license": "MIT",
        "kind": "adapter",
        "available": _GRAPH_RAG_AGENT_AVAILABLE,
        "load_error": _GRAPH_RAG_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_graph_rag_agent_available",
            "graph_rag_agent_memory_add",
            "graph_rag_agent_memory_search",
        ],
    }


__all__ = [
    "is_graph_rag_agent_available",
    "graph_rag_agent_memory_add",
    "graph_rag_agent_memory_search",
    "graph_rag_agent_get_info",
]

if _GRAPH_RAG_AGENT_AVAILABLE:
    _logger.info("graph-rag-agent adapter configured")
else:
    _logger.debug("graph-rag-agent adapter not configured")
