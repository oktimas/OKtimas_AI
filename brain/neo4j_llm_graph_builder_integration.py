"""Neo4j LLM Graph Builder integration for OKTIMAS.

Neo4j LLM Graph Builder (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/neo4j-labs/llm-graph-builder

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEO4J_LLM_GRAPH_BUILDER_URL',)
_NEO4J_LLM_GRAPH_BUILDER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEO4J_LLM_GRAPH_BUILDER_ENDPOINT = _val
        break
_NEO4J_LLM_GRAPH_BUILDER_AVAILABLE = bool(_NEO4J_LLM_GRAPH_BUILDER_ENDPOINT)
_NEO4J_LLM_GRAPH_BUILDER_IMPORT_ERROR = None if _NEO4J_LLM_GRAPH_BUILDER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Neo4j LLM Graph Builder adapter"
)


_logger = logging.getLogger("oktimas.neo4j_llm_graph_builder")


def is_neo4j_llm_graph_builder_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEO4J_LLM_GRAPH_BUILDER_AVAILABLE


def neo4j_llm_graph_builder_memory_add(text: str, namespace: str = "neo4j_llm_graph_builder") -> str:
    """Store a note in the OKTIMAS memory layer under the Neo4j LLM Graph Builder namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neo4j_llm_graph_builder_memory_search(query: str, namespace: str = "neo4j_llm_graph_builder", k: int = 3) -> list:
    """Search OKTIMAS memory for Neo4j LLM Graph Builder notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neo4j_llm_graph_builder_get_info() -> dict:
    """Return Neo4j LLM Graph Builder integration info for discovery/registry."""
    return {
        "name": "Neo4j LLM Graph Builder",
        "repo": "https://github.com/neo4j-labs/llm-graph-builder",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEO4J_LLM_GRAPH_BUILDER_AVAILABLE,
        "load_error": _NEO4J_LLM_GRAPH_BUILDER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_neo4j_llm_graph_builder_available",
            "neo4j_llm_graph_builder_memory_add",
            "neo4j_llm_graph_builder_memory_search",
        ],
    }


__all__ = [
    "is_neo4j_llm_graph_builder_available",
    "neo4j_llm_graph_builder_memory_add",
    "neo4j_llm_graph_builder_memory_search",
    "neo4j_llm_graph_builder_get_info",
]

if _NEO4J_LLM_GRAPH_BUILDER_AVAILABLE:
    _logger.info("Neo4j LLM Graph Builder adapter configured")
else:
    _logger.debug("Neo4j LLM Graph Builder adapter not configured")
