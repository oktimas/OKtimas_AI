"""LLMWare integration for OKTIMAS.

LLMWare (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/llmware-ai/llmware

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLMWARE_URL',)
_LLMWARE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLMWARE_ENDPOINT = _val
        break
_LLMWARE_AVAILABLE = bool(_LLMWARE_ENDPOINT)
_LLMWARE_IMPORT_ERROR = None if _LLMWARE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LLMWare adapter"
)


_logger = logging.getLogger("oktimas.llmware")


def is_llmware_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLMWARE_AVAILABLE


def llmware_memory_add(text: str, namespace: str = "llmware") -> str:
    """Store a note in the OKTIMAS memory layer under the LLMWare namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llmware_memory_search(query: str, namespace: str = "llmware", k: int = 3) -> list:
    """Search OKTIMAS memory for LLMWare notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llmware_get_info() -> dict:
    """Return LLMWare integration info for discovery/registry."""
    return {
        "name": "LLMWare",
        "repo": "https://github.com/llmware-ai/llmware",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLMWARE_AVAILABLE,
        "load_error": _LLMWARE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llmware_available",
            "llmware_memory_add",
            "llmware_memory_search",
        ],
    }


__all__ = [
    "is_llmware_available",
    "llmware_memory_add",
    "llmware_memory_search",
    "llmware_get_info",
]

if _LLMWARE_AVAILABLE:
    _logger.info("LLMWare adapter configured")
else:
    _logger.debug("LLMWare adapter not configured")
