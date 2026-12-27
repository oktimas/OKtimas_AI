"""Langchain-Chatchat integration for OKTIMAS.

Langchain-Chatchat (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chatchat-space/langchain-chatchat

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHATCHAT_SPACE_LANGCHAIN_CHATCHAT_URL',)
_CHATCHAT_SPACE_LANGCHAIN_CHATCHAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHATCHAT_SPACE_LANGCHAIN_CHATCHAT_ENDPOINT = _val
        break
_CHATCHAT_SPACE_LANGCHAIN_CHATCHAT_AVAILABLE = bool(_CHATCHAT_SPACE_LANGCHAIN_CHATCHAT_ENDPOINT)
_CHATCHAT_SPACE_LANGCHAIN_CHATCHAT_IMPORT_ERROR = None if _CHATCHAT_SPACE_LANGCHAIN_CHATCHAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Langchain-Chatchat adapter"
)


_logger = logging.getLogger("oktimas.chatchat_space_langchain_chatchat")


def is_chatchat_space_langchain_chatchat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHATCHAT_SPACE_LANGCHAIN_CHATCHAT_AVAILABLE


def chatchat_space_langchain_chatchat_memory_add(text: str, namespace: str = "chatchat_space_langchain_chatchat") -> str:
    """Store a note in the OKTIMAS memory layer under the Langchain-Chatchat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chatchat_space_langchain_chatchat_memory_search(query: str, namespace: str = "chatchat_space_langchain_chatchat", k: int = 3) -> list:
    """Search OKTIMAS memory for Langchain-Chatchat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chatchat_space_langchain_chatchat_get_info() -> dict:
    """Return Langchain-Chatchat integration info for discovery/registry."""
    return {
        "name": "Langchain-Chatchat",
        "repo": "https://github.com/chatchat-space/langchain-chatchat",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _CHATCHAT_SPACE_LANGCHAIN_CHATCHAT_AVAILABLE,
        "load_error": _CHATCHAT_SPACE_LANGCHAIN_CHATCHAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chatchat_space_langchain_chatchat_available",
            "chatchat_space_langchain_chatchat_memory_add",
            "chatchat_space_langchain_chatchat_memory_search",
        ],
    }


__all__ = [
    "is_chatchat_space_langchain_chatchat_available",
    "chatchat_space_langchain_chatchat_memory_add",
    "chatchat_space_langchain_chatchat_memory_search",
    "chatchat_space_langchain_chatchat_get_info",
]

if _CHATCHAT_SPACE_LANGCHAIN_CHATCHAT_AVAILABLE:
    _logger.info("Langchain-Chatchat adapter configured")
else:
    _logger.debug("Langchain-Chatchat adapter not configured")
