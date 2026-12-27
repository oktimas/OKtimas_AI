"""Langchain-Chatchat integration for OKTIMAS.

Langchain-Chatchat (Apache-2.0) [64] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chatchat-space/Langchain-Chatchat

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGCHAIN_CHATCHAT_I_URL',)
_LANGCHAIN_CHATCHAT_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGCHAIN_CHATCHAT_I_ENDPOINT = _val
        break
_LANGCHAIN_CHATCHAT_I_AVAILABLE = bool(_LANGCHAIN_CHATCHAT_I_ENDPOINT)
_LANGCHAIN_CHATCHAT_I_IMPORT_ERROR = None if _LANGCHAIN_CHATCHAT_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Langchain-Chatchat adapter"
)


_logger = logging.getLogger("oktimas.langchain_chatchat_i")


def is_langchain_chatchat_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGCHAIN_CHATCHAT_I_AVAILABLE


def langchain_chatchat_i_memory_add(text: str, namespace: str = "langchain_chatchat_i") -> str:
    """Store a note in the OKTIMAS memory layer under the Langchain-Chatchat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langchain_chatchat_i_memory_search(query: str, namespace: str = "langchain_chatchat_i", k: int = 3) -> list:
    """Search OKTIMAS memory for Langchain-Chatchat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langchain_chatchat_i_get_info() -> dict:
    """Return Langchain-Chatchat integration info for discovery/registry."""
    return {
        "name": "Langchain-Chatchat",
        "repo": "https://github.com/chatchat-space/Langchain-Chatchat",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _LANGCHAIN_CHATCHAT_I_AVAILABLE,
        "load_error": _LANGCHAIN_CHATCHAT_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_langchain_chatchat_i_available",
            "langchain_chatchat_i_memory_add",
            "langchain_chatchat_i_memory_search",
        ],
    }


__all__ = [
    "is_langchain_chatchat_i_available",
    "langchain_chatchat_i_memory_add",
    "langchain_chatchat_i_memory_search",
    "langchain_chatchat_i_get_info",
]

if _LANGCHAIN_CHATCHAT_I_AVAILABLE:
    _logger.info("Langchain-Chatchat adapter configured")
else:
    _logger.debug("Langchain-Chatchat adapter not configured")
