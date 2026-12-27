"""langchainjs integration for OKTIMAS.

langchainjs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain-ai/langchainjs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGCHAINJS_URL',)
_LANGCHAINJS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGCHAINJS_ENDPOINT = _val
        break
_LANGCHAINJS_AVAILABLE = bool(_LANGCHAINJS_ENDPOINT)
_LANGCHAINJS_IMPORT_ERROR = None if _LANGCHAINJS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the langchainjs adapter"
)


_logger = logging.getLogger("oktimas.langchainjs")


def is_langchainjs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGCHAINJS_AVAILABLE


def langchainjs_memory_add(text: str, namespace: str = "langchainjs") -> str:
    """Store a note in the OKTIMAS memory layer under the langchainjs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langchainjs_memory_search(query: str, namespace: str = "langchainjs", k: int = 3) -> list:
    """Search OKTIMAS memory for langchainjs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langchainjs_get_info() -> dict:
    """Return langchainjs integration info for discovery/registry."""
    return {
        "name": "langchainjs",
        "repo": "https://github.com/langchain-ai/langchainjs",
        "license": "unverified",
        "kind": "adapter",
        "available": _LANGCHAINJS_AVAILABLE,
        "load_error": _LANGCHAINJS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_langchainjs_available",
            "langchainjs_memory_add",
            "langchainjs_memory_search",
        ],
    }


__all__ = [
    "is_langchainjs_available",
    "langchainjs_memory_add",
    "langchainjs_memory_search",
    "langchainjs_get_info",
]

if _LANGCHAINJS_AVAILABLE:
    _logger.info("langchainjs adapter configured")
else:
    _logger.debug("langchainjs adapter not configured")
