"""RAG-Web-UI integration for OKTIMAS.

RAG-Web-UI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rag-web-ui/rag-web-ui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAG_WEB_UI_URL',)
_RAG_WEB_UI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAG_WEB_UI_ENDPOINT = _val
        break
_RAG_WEB_UI_AVAILABLE = bool(_RAG_WEB_UI_ENDPOINT)
_RAG_WEB_UI_IMPORT_ERROR = None if _RAG_WEB_UI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RAG-Web-UI adapter"
)


_logger = logging.getLogger("oktimas.rag_web_ui")


def is_rag_web_ui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAG_WEB_UI_AVAILABLE


def rag_web_ui_memory_add(text: str, namespace: str = "rag_web_ui") -> str:
    """Store a note in the OKTIMAS memory layer under the RAG-Web-UI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rag_web_ui_memory_search(query: str, namespace: str = "rag_web_ui", k: int = 3) -> list:
    """Search OKTIMAS memory for RAG-Web-UI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rag_web_ui_get_info() -> dict:
    """Return RAG-Web-UI integration info for discovery/registry."""
    return {
        "name": "RAG-Web-UI",
        "repo": "https://github.com/rag-web-ui/rag-web-ui",
        "license": "unverified",
        "kind": "adapter",
        "available": _RAG_WEB_UI_AVAILABLE,
        "load_error": _RAG_WEB_UI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rag_web_ui_available",
            "rag_web_ui_memory_add",
            "rag_web_ui_memory_search",
        ],
    }


__all__ = [
    "is_rag_web_ui_available",
    "rag_web_ui_memory_add",
    "rag_web_ui_memory_search",
    "rag_web_ui_get_info",
]

if _RAG_WEB_UI_AVAILABLE:
    _logger.info("RAG-Web-UI adapter configured")
else:
    _logger.debug("RAG-Web-UI adapter not configured")
