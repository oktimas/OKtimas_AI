"""node-DeepResearch integration for OKTIMAS.

node-DeepResearch (Apache-2.0) [B58] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jina-ai/node-DeepResearch

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NODE_DEEP_RESEARCH_DIR',)
_NODE_DEEP_RESEARCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NODE_DEEP_RESEARCH_ENDPOINT = _val
        break
_NODE_DEEP_RESEARCH_AVAILABLE = bool(_NODE_DEEP_RESEARCH_ENDPOINT)
_NODE_DEEP_RESEARCH_IMPORT_ERROR = None if _NODE_DEEP_RESEARCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the node-DeepResearch adapter"
)


_logger = logging.getLogger("oktimas.node_deep_research")


def is_node_deep_research_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NODE_DEEP_RESEARCH_AVAILABLE


def node_deep_research_memory_add(text: str, namespace: str = "node_deep_research") -> str:
    """Store a note in the OKTIMAS memory layer under the node-DeepResearch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def node_deep_research_memory_search(query: str, namespace: str = "node_deep_research", k: int = 3) -> list:
    """Search OKTIMAS memory for node-DeepResearch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def node_deep_research_get_info() -> dict:
    """Return node-DeepResearch integration info for discovery/registry."""
    return {
        "name": "node-DeepResearch",
        "repo": "https://github.com/jina-ai/node-DeepResearch",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _NODE_DEEP_RESEARCH_AVAILABLE,
        "load_error": _NODE_DEEP_RESEARCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_node_deep_research_available",
            "node_deep_research_memory_add",
            "node_deep_research_memory_search",
        ],
    }


__all__ = [
    "is_node_deep_research_available",
    "node_deep_research_memory_add",
    "node_deep_research_memory_search",
    "node_deep_research_get_info",
]

if _NODE_DEEP_RESEARCH_AVAILABLE:
    _logger.info("node-DeepResearch adapter configured")
else:
    _logger.debug("node-DeepResearch adapter not configured")
