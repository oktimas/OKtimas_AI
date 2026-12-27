"""Graph Fraud Detection Papers integration for OKTIMAS.

Graph Fraud Detection Papers (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/safe-graph/graph-fraud-detection-papers

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRAPH_FRAUD_DETECTION_PAPERS_URL',)
_GRAPH_FRAUD_DETECTION_PAPERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRAPH_FRAUD_DETECTION_PAPERS_ENDPOINT = _val
        break
_GRAPH_FRAUD_DETECTION_PAPERS_AVAILABLE = bool(_GRAPH_FRAUD_DETECTION_PAPERS_ENDPOINT)
_GRAPH_FRAUD_DETECTION_PAPERS_IMPORT_ERROR = None if _GRAPH_FRAUD_DETECTION_PAPERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Graph Fraud Detection Papers adapter"
)


_logger = logging.getLogger("oktimas.graph_fraud_detection_papers")


def is_graph_fraud_detection_papers_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRAPH_FRAUD_DETECTION_PAPERS_AVAILABLE


def graph_fraud_detection_papers_memory_add(text: str, namespace: str = "graph_fraud_detection_papers") -> str:
    """Store a note in the OKTIMAS memory layer under the Graph Fraud Detection Papers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def graph_fraud_detection_papers_memory_search(query: str, namespace: str = "graph_fraud_detection_papers", k: int = 3) -> list:
    """Search OKTIMAS memory for Graph Fraud Detection Papers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def graph_fraud_detection_papers_get_info() -> dict:
    """Return Graph Fraud Detection Papers integration info for discovery/registry."""
    return {
        "name": "Graph Fraud Detection Papers",
        "repo": "https://github.com/safe-graph/graph-fraud-detection-papers",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRAPH_FRAUD_DETECTION_PAPERS_AVAILABLE,
        "load_error": _GRAPH_FRAUD_DETECTION_PAPERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_graph_fraud_detection_papers_available",
            "graph_fraud_detection_papers_memory_add",
            "graph_fraud_detection_papers_memory_search",
        ],
    }


__all__ = [
    "is_graph_fraud_detection_papers_available",
    "graph_fraud_detection_papers_memory_add",
    "graph_fraud_detection_papers_memory_search",
    "graph_fraud_detection_papers_get_info",
]

if _GRAPH_FRAUD_DETECTION_PAPERS_AVAILABLE:
    _logger.info("Graph Fraud Detection Papers adapter configured")
else:
    _logger.debug("Graph Fraud Detection Papers adapter not configured")
