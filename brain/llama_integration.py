"""Llama integration for OKTIMAS.

Llama (Llama-2) [B146] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/meta-llama/llama

License: Llama-2. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLAMA_DIR',)
_LLAMA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLAMA_ENDPOINT = _val
        break
_LLAMA_AVAILABLE = bool(_LLAMA_ENDPOINT)
_LLAMA_IMPORT_ERROR = None if _LLAMA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Llama adapter"
)


_logger = logging.getLogger("oktimas.llama")


def is_llama_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLAMA_AVAILABLE


def llama_memory_add(text: str, namespace: str = "llama") -> str:
    """Store a note in the OKTIMAS memory layer under the Llama namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llama_memory_search(query: str, namespace: str = "llama", k: int = 3) -> list:
    """Search OKTIMAS memory for Llama notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llama_get_info() -> dict:
    """Return Llama integration info for discovery/registry."""
    return {
        "name": "Llama",
        "repo": "https://github.com/meta-llama/llama",
        "license": "Llama-2",
        "kind": "adapter",
        "available": _LLAMA_AVAILABLE,
        "load_error": _LLAMA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llama_available",
            "llama_memory_add",
            "llama_memory_search",
        ],
    }


__all__ = [
    "is_llama_available",
    "llama_memory_add",
    "llama_memory_search",
    "llama_get_info",
]

if _LLAMA_AVAILABLE:
    _logger.info("Llama adapter configured")
else:
    _logger.debug("Llama adapter not configured")
