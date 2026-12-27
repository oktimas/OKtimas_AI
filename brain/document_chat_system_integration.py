"""Document-Chat-System integration for OKTIMAS.

Document-Chat-System (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/watat83/document-chat-system

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOCUMENT_CHAT_SYSTEM_URL',)
_DOCUMENT_CHAT_SYSTEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCUMENT_CHAT_SYSTEM_ENDPOINT = _val
        break
_DOCUMENT_CHAT_SYSTEM_AVAILABLE = bool(_DOCUMENT_CHAT_SYSTEM_ENDPOINT)
_DOCUMENT_CHAT_SYSTEM_IMPORT_ERROR = None if _DOCUMENT_CHAT_SYSTEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Document-Chat-System adapter"
)


_logger = logging.getLogger("oktimas.document_chat_system")


def is_document_chat_system_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCUMENT_CHAT_SYSTEM_AVAILABLE


def document_chat_system_memory_add(text: str, namespace: str = "document_chat_system") -> str:
    """Store a note in the OKTIMAS memory layer under the Document-Chat-System namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def document_chat_system_memory_search(query: str, namespace: str = "document_chat_system", k: int = 3) -> list:
    """Search OKTIMAS memory for Document-Chat-System notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def document_chat_system_get_info() -> dict:
    """Return Document-Chat-System integration info for discovery/registry."""
    return {
        "name": "Document-Chat-System",
        "repo": "https://github.com/watat83/document-chat-system",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOCUMENT_CHAT_SYSTEM_AVAILABLE,
        "load_error": _DOCUMENT_CHAT_SYSTEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_document_chat_system_available",
            "document_chat_system_memory_add",
            "document_chat_system_memory_search",
        ],
    }


__all__ = [
    "is_document_chat_system_available",
    "document_chat_system_memory_add",
    "document_chat_system_memory_search",
    "document_chat_system_get_info",
]

if _DOCUMENT_CHAT_SYSTEM_AVAILABLE:
    _logger.info("Document-Chat-System adapter configured")
else:
    _logger.debug("Document-Chat-System adapter not configured")
