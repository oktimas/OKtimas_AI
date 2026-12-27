"""LLaSA integration for OKTIMAS.

LLaSA (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zhenye234/llasa_training

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLASA_URL',)
_LLASA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLASA_ENDPOINT = _val
        break
_LLASA_AVAILABLE = bool(_LLASA_ENDPOINT)
_LLASA_IMPORT_ERROR = None if _LLASA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LLaSA adapter"
)


_logger = logging.getLogger("oktimas.llasa")


def is_llasa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLASA_AVAILABLE


def llasa_memory_add(text: str, namespace: str = "llasa") -> str:
    """Store a note in the OKTIMAS memory layer under the LLaSA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llasa_memory_search(query: str, namespace: str = "llasa", k: int = 3) -> list:
    """Search OKTIMAS memory for LLaSA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llasa_get_info() -> dict:
    """Return LLaSA integration info for discovery/registry."""
    return {
        "name": "LLaSA",
        "repo": "https://github.com/zhenye234/llasa_training",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLASA_AVAILABLE,
        "load_error": _LLASA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llasa_available",
            "llasa_memory_add",
            "llasa_memory_search",
        ],
    }


__all__ = [
    "is_llasa_available",
    "llasa_memory_add",
    "llasa_memory_search",
    "llasa_get_info",
]

if _LLASA_AVAILABLE:
    _logger.info("LLaSA adapter configured")
else:
    _logger.debug("LLaSA adapter not configured")
