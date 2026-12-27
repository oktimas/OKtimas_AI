"""Llama 3 integration for OKTIMAS.

Llama 3 (Llama-3) [B147] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/meta-llama/llama3

License: Llama-3. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLAMA3_DIR',)
_LLAMA3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLAMA3_ENDPOINT = _val
        break
_LLAMA3_AVAILABLE = bool(_LLAMA3_ENDPOINT)
_LLAMA3_IMPORT_ERROR = None if _LLAMA3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Llama 3 adapter"
)


_logger = logging.getLogger("oktimas.llama3")


def is_llama3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLAMA3_AVAILABLE


def llama3_memory_add(text: str, namespace: str = "llama3") -> str:
    """Store a note in the OKTIMAS memory layer under the Llama 3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llama3_memory_search(query: str, namespace: str = "llama3", k: int = 3) -> list:
    """Search OKTIMAS memory for Llama 3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llama3_get_info() -> dict:
    """Return Llama 3 integration info for discovery/registry."""
    return {
        "name": "Llama 3",
        "repo": "https://github.com/meta-llama/llama3",
        "license": "Llama-3",
        "kind": "adapter",
        "available": _LLAMA3_AVAILABLE,
        "load_error": _LLAMA3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llama3_available",
            "llama3_memory_add",
            "llama3_memory_search",
        ],
    }


__all__ = [
    "is_llama3_available",
    "llama3_memory_add",
    "llama3_memory_search",
    "llama3_get_info",
]

if _LLAMA3_AVAILABLE:
    _logger.info("Llama 3 adapter configured")
else:
    _logger.debug("Llama 3 adapter not configured")
