"""LangGraph Supervisor integration for OKTIMAS.

LangGraph Supervisor (unverified) [326] — optional Python package bridge with OKTIMAS memory.
https://github.com/langchain-ai/langgraph-supervisor-py

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LANGGRAPH_SUPERVISOR_AVAILABLE = False
_LANGGRAPH_SUPERVISOR_IMPORT_ERROR = None
try:
    import langgraph_supervisor  # type: ignore
    _LANGGRAPH_SUPERVISOR_AVAILABLE = True
    _LANGGRAPH_SUPERVISOR_IMPORT_ERROR = None
except BaseException as exc:
    _LANGGRAPH_SUPERVISOR_AVAILABLE = False
    _LANGGRAPH_SUPERVISOR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.langgraph_supervisor")
_ENV_REQUIRED = ('LANGGRAPH_SUPERVISOR_URL',)


def is_langgraph_supervisor_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LANGGRAPH_SUPERVISOR_AVAILABLE


def langgraph_supervisor_memory_add(text: str, namespace: str = "langgraph_supervisor") -> str:
    """Store a note in the OKTIMAS memory layer under the LangGraph Supervisor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langgraph_supervisor_memory_search(query: str, namespace: str = "langgraph_supervisor", k: int = 3) -> list:
    """Search OKTIMAS memory for LangGraph Supervisor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langgraph_supervisor_get_info() -> dict:
    """Return LangGraph Supervisor integration info for discovery/registry."""
    info = {
        "name": "LangGraph Supervisor",
        "repo": "https://github.com/langchain-ai/langgraph-supervisor-py",
        "license": "unverified",
        "package": "langgraph-supervisor",
        "available": _LANGGRAPH_SUPERVISOR_AVAILABLE,
        "load_error": _LANGGRAPH_SUPERVISOR_IMPORT_ERROR,
        "capabilities": [
            "is_langgraph_supervisor_available",
            "langgraph_supervisor_memory_add",
            "langgraph_supervisor_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_langgraph_supervisor_available",
    "langgraph_supervisor_memory_add",
    "langgraph_supervisor_memory_search",
    "langgraph_supervisor_get_info",
]

if _LANGGRAPH_SUPERVISOR_AVAILABLE:
    _logger.info("LangGraph Supervisor integration loaded")
else:
    _logger.debug("LangGraph Supervisor not available - no-op bridge")
