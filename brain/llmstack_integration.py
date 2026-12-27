"""LLMStack integration for OKTIMAS.

LLMStack (NOASSERTION) [83] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/trypromptly/LLMStack

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLMSTACK_URL',)
_LLMSTACK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLMSTACK_ENDPOINT = _val
        break
_LLMSTACK_AVAILABLE = bool(_LLMSTACK_ENDPOINT)
_LLMSTACK_IMPORT_ERROR = None if _LLMSTACK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LLMStack adapter"
)


_logger = logging.getLogger("oktimas.llmstack")


def is_llmstack_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLMSTACK_AVAILABLE


def llmstack_memory_add(text: str, namespace: str = "llmstack") -> str:
    """Store a note in the OKTIMAS memory layer under the LLMStack namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llmstack_memory_search(query: str, namespace: str = "llmstack", k: int = 3) -> list:
    """Search OKTIMAS memory for LLMStack notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llmstack_get_info() -> dict:
    """Return LLMStack integration info for discovery/registry."""
    return {
        "name": "LLMStack",
        "repo": "https://github.com/trypromptly/LLMStack",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _LLMSTACK_AVAILABLE,
        "load_error": _LLMSTACK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llmstack_available",
            "llmstack_memory_add",
            "llmstack_memory_search",
        ],
    }


__all__ = [
    "is_llmstack_available",
    "llmstack_memory_add",
    "llmstack_memory_search",
    "llmstack_get_info",
]

if _LLMSTACK_AVAILABLE:
    _logger.info("LLMStack adapter configured")
else:
    _logger.debug("LLMStack adapter not configured")
