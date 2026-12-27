"""Local_Pdf_Chat_RAG integration for OKTIMAS.

Local_Pdf_Chat_RAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/weiwill88/Local_Pdf_Chat_RAG

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LOCAL_PDF_CHAT_RAG_URL',)
_LOCAL_PDF_CHAT_RAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOCAL_PDF_CHAT_RAG_ENDPOINT = _val
        break
_LOCAL_PDF_CHAT_RAG_AVAILABLE = bool(_LOCAL_PDF_CHAT_RAG_ENDPOINT)
_LOCAL_PDF_CHAT_RAG_IMPORT_ERROR = None if _LOCAL_PDF_CHAT_RAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Local_Pdf_Chat_RAG adapter"
)


_logger = logging.getLogger("oktimas.local_pdf_chat_rag")


def is_local_pdf_chat_rag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOCAL_PDF_CHAT_RAG_AVAILABLE


def local_pdf_chat_rag_memory_add(text: str, namespace: str = "local_pdf_chat_rag") -> str:
    """Store a note in the OKTIMAS memory layer under the Local_Pdf_Chat_RAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def local_pdf_chat_rag_memory_search(query: str, namespace: str = "local_pdf_chat_rag", k: int = 3) -> list:
    """Search OKTIMAS memory for Local_Pdf_Chat_RAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def local_pdf_chat_rag_get_info() -> dict:
    """Return Local_Pdf_Chat_RAG integration info for discovery/registry."""
    return {
        "name": "Local_Pdf_Chat_RAG",
        "repo": "https://github.com/weiwill88/Local_Pdf_Chat_RAG",
        "license": "unverified",
        "kind": "adapter",
        "available": _LOCAL_PDF_CHAT_RAG_AVAILABLE,
        "load_error": _LOCAL_PDF_CHAT_RAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_local_pdf_chat_rag_available",
            "local_pdf_chat_rag_memory_add",
            "local_pdf_chat_rag_memory_search",
        ],
    }


__all__ = [
    "is_local_pdf_chat_rag_available",
    "local_pdf_chat_rag_memory_add",
    "local_pdf_chat_rag_memory_search",
    "local_pdf_chat_rag_get_info",
]

if _LOCAL_PDF_CHAT_RAG_AVAILABLE:
    _logger.info("Local_Pdf_Chat_RAG adapter configured")
else:
    _logger.debug("Local_Pdf_Chat_RAG adapter not configured")
