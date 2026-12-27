"""context7 integration for OKTIMAS.

context7 (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/upstash/context7

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UPSTASH_CONTEXT7_URL',)
_UPSTASH_CONTEXT7_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UPSTASH_CONTEXT7_ENDPOINT = _val
        break
_UPSTASH_CONTEXT7_AVAILABLE = bool(_UPSTASH_CONTEXT7_ENDPOINT)
_UPSTASH_CONTEXT7_IMPORT_ERROR = None if _UPSTASH_CONTEXT7_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the context7 adapter"
)


_logger = logging.getLogger("oktimas.upstash_context7")


def is_upstash_context7_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UPSTASH_CONTEXT7_AVAILABLE


def upstash_context7_memory_add(text: str, namespace: str = "upstash_context7") -> str:
    """Store a note in the OKTIMAS memory layer under the context7 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def upstash_context7_memory_search(query: str, namespace: str = "upstash_context7", k: int = 3) -> list:
    """Search OKTIMAS memory for context7 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def upstash_context7_get_info() -> dict:
    """Return context7 integration info for discovery/registry."""
    return {
        "name": "context7",
        "repo": "https://github.com/upstash/context7",
        "license": "MIT",
        "kind": "adapter",
        "available": _UPSTASH_CONTEXT7_AVAILABLE,
        "load_error": _UPSTASH_CONTEXT7_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_upstash_context7_available",
            "upstash_context7_memory_add",
            "upstash_context7_memory_search",
        ],
    }


__all__ = [
    "is_upstash_context7_available",
    "upstash_context7_memory_add",
    "upstash_context7_memory_search",
    "upstash_context7_get_info",
]

if _UPSTASH_CONTEXT7_AVAILABLE:
    _logger.info("context7 adapter configured")
else:
    _logger.debug("context7 adapter not configured")
