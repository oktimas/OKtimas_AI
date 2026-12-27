"""anything-llm integration for OKTIMAS.

anything-llm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Mintplex-Labs/anything-llm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANYTHING_LLM_URL',)
_ANYTHING_LLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANYTHING_LLM_ENDPOINT = _val
        break
_ANYTHING_LLM_AVAILABLE = bool(_ANYTHING_LLM_ENDPOINT)
_ANYTHING_LLM_IMPORT_ERROR = None if _ANYTHING_LLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the anything-llm adapter"
)


_logger = logging.getLogger("oktimas.anything_llm")


def is_anything_llm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANYTHING_LLM_AVAILABLE


def anything_llm_memory_add(text: str, namespace: str = "anything_llm") -> str:
    """Store a note in the OKTIMAS memory layer under the anything-llm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anything_llm_memory_search(query: str, namespace: str = "anything_llm", k: int = 3) -> list:
    """Search OKTIMAS memory for anything-llm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anything_llm_get_info() -> dict:
    """Return anything-llm integration info for discovery/registry."""
    return {
        "name": "anything-llm",
        "repo": "https://github.com/Mintplex-Labs/anything-llm",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANYTHING_LLM_AVAILABLE,
        "load_error": _ANYTHING_LLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anything_llm_available",
            "anything_llm_memory_add",
            "anything_llm_memory_search",
        ],
    }


__all__ = [
    "is_anything_llm_available",
    "anything_llm_memory_add",
    "anything_llm_memory_search",
    "anything_llm_get_info",
]

if _ANYTHING_LLM_AVAILABLE:
    _logger.info("anything-llm adapter configured")
else:
    _logger.debug("anything-llm adapter not configured")
