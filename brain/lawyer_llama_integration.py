"""Lawyer LLaMA integration for OKTIMAS.

Lawyer LLaMA (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/andrewzhe/lawyer-llama

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LAWYER_LLAMA_URL',)
_LAWYER_LLAMA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LAWYER_LLAMA_ENDPOINT = _val
        break
_LAWYER_LLAMA_AVAILABLE = bool(_LAWYER_LLAMA_ENDPOINT)
_LAWYER_LLAMA_IMPORT_ERROR = None if _LAWYER_LLAMA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Lawyer LLaMA adapter"
)


_logger = logging.getLogger("oktimas.lawyer_llama")


def is_lawyer_llama_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LAWYER_LLAMA_AVAILABLE


def lawyer_llama_memory_add(text: str, namespace: str = "lawyer_llama") -> str:
    """Store a note in the OKTIMAS memory layer under the Lawyer LLaMA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lawyer_llama_memory_search(query: str, namespace: str = "lawyer_llama", k: int = 3) -> list:
    """Search OKTIMAS memory for Lawyer LLaMA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lawyer_llama_get_info() -> dict:
    """Return Lawyer LLaMA integration info for discovery/registry."""
    return {
        "name": "Lawyer LLaMA",
        "repo": "https://github.com/andrewzhe/lawyer-llama",
        "license": "unverified",
        "kind": "adapter",
        "available": _LAWYER_LLAMA_AVAILABLE,
        "load_error": _LAWYER_LLAMA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lawyer_llama_available",
            "lawyer_llama_memory_add",
            "lawyer_llama_memory_search",
        ],
    }


__all__ = [
    "is_lawyer_llama_available",
    "lawyer_llama_memory_add",
    "lawyer_llama_memory_search",
    "lawyer_llama_get_info",
]

if _LAWYER_LLAMA_AVAILABLE:
    _logger.info("Lawyer LLaMA adapter configured")
else:
    _logger.debug("Lawyer LLaMA adapter not configured")
