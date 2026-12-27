"""GraphRAG-Local-UI integration for OKTIMAS.

GraphRAG-Local-UI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/severian42/GraphRAG-Local-UI

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRAPHRAG_LOCAL_UI_URL',)
_GRAPHRAG_LOCAL_UI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRAPHRAG_LOCAL_UI_ENDPOINT = _val
        break
_GRAPHRAG_LOCAL_UI_AVAILABLE = bool(_GRAPHRAG_LOCAL_UI_ENDPOINT)
_GRAPHRAG_LOCAL_UI_IMPORT_ERROR = None if _GRAPHRAG_LOCAL_UI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GraphRAG-Local-UI adapter"
)


_logger = logging.getLogger("oktimas.graphrag_local_ui")


def is_graphrag_local_ui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRAPHRAG_LOCAL_UI_AVAILABLE


def graphrag_local_ui_memory_add(text: str, namespace: str = "graphrag_local_ui") -> str:
    """Store a note in the OKTIMAS memory layer under the GraphRAG-Local-UI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def graphrag_local_ui_memory_search(query: str, namespace: str = "graphrag_local_ui", k: int = 3) -> list:
    """Search OKTIMAS memory for GraphRAG-Local-UI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def graphrag_local_ui_get_info() -> dict:
    """Return GraphRAG-Local-UI integration info for discovery/registry."""
    return {
        "name": "GraphRAG-Local-UI",
        "repo": "https://github.com/severian42/GraphRAG-Local-UI",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRAPHRAG_LOCAL_UI_AVAILABLE,
        "load_error": _GRAPHRAG_LOCAL_UI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_graphrag_local_ui_available",
            "graphrag_local_ui_memory_add",
            "graphrag_local_ui_memory_search",
        ],
    }


__all__ = [
    "is_graphrag_local_ui_available",
    "graphrag_local_ui_memory_add",
    "graphrag_local_ui_memory_search",
    "graphrag_local_ui_get_info",
]

if _GRAPHRAG_LOCAL_UI_AVAILABLE:
    _logger.info("GraphRAG-Local-UI adapter configured")
else:
    _logger.debug("GraphRAG-Local-UI adapter not configured")
