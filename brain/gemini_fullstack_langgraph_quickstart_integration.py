"""gemini-fullstack-langgraph-quickstart integration for OKTIMAS.

gemini-fullstack-langgraph-quickstart (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GEMINI_FULLSTACK_LANGGRAPH_QUICKSTART_URL',)
_GEMINI_FULLSTACK_LANGGRAPH_QUICKSTART_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GEMINI_FULLSTACK_LANGGRAPH_QUICKSTART_ENDPOINT = _val
        break
_GEMINI_FULLSTACK_LANGGRAPH_QUICKSTART_AVAILABLE = bool(_GEMINI_FULLSTACK_LANGGRAPH_QUICKSTART_ENDPOINT)
_GEMINI_FULLSTACK_LANGGRAPH_QUICKSTART_IMPORT_ERROR = None if _GEMINI_FULLSTACK_LANGGRAPH_QUICKSTART_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gemini-fullstack-langgraph-quickstart adapter"
)


_logger = logging.getLogger("oktimas.gemini_fullstack_langgraph_quickstart")


def is_gemini_fullstack_langgraph_quickstart_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GEMINI_FULLSTACK_LANGGRAPH_QUICKSTART_AVAILABLE


def gemini_fullstack_langgraph_quickstart_memory_add(text: str, namespace: str = "gemini_fullstack_langgraph_quickstart") -> str:
    """Store a note in the OKTIMAS memory layer under the gemini-fullstack-langgraph-quickstart namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gemini_fullstack_langgraph_quickstart_memory_search(query: str, namespace: str = "gemini_fullstack_langgraph_quickstart", k: int = 3) -> list:
    """Search OKTIMAS memory for gemini-fullstack-langgraph-quickstart notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gemini_fullstack_langgraph_quickstart_get_info() -> dict:
    """Return gemini-fullstack-langgraph-quickstart integration info for discovery/registry."""
    return {
        "name": "gemini-fullstack-langgraph-quickstart",
        "repo": "https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart",
        "license": "unverified",
        "kind": "adapter",
        "available": _GEMINI_FULLSTACK_LANGGRAPH_QUICKSTART_AVAILABLE,
        "load_error": _GEMINI_FULLSTACK_LANGGRAPH_QUICKSTART_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gemini_fullstack_langgraph_quickstart_available",
            "gemini_fullstack_langgraph_quickstart_memory_add",
            "gemini_fullstack_langgraph_quickstart_memory_search",
        ],
    }


__all__ = [
    "is_gemini_fullstack_langgraph_quickstart_available",
    "gemini_fullstack_langgraph_quickstart_memory_add",
    "gemini_fullstack_langgraph_quickstart_memory_search",
    "gemini_fullstack_langgraph_quickstart_get_info",
]

if _GEMINI_FULLSTACK_LANGGRAPH_QUICKSTART_AVAILABLE:
    _logger.info("gemini-fullstack-langgraph-quickstart adapter configured")
else:
    _logger.debug("gemini-fullstack-langgraph-quickstart adapter not configured")
