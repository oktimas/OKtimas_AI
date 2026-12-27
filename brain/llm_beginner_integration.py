"""llm-beginner integration for OKTIMAS.

llm-beginner (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nndl/llm-beginner

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLM_BEGINNER_URL',)
_LLM_BEGINNER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLM_BEGINNER_ENDPOINT = _val
        break
_LLM_BEGINNER_AVAILABLE = bool(_LLM_BEGINNER_ENDPOINT)
_LLM_BEGINNER_IMPORT_ERROR = None if _LLM_BEGINNER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the llm-beginner adapter"
)


_logger = logging.getLogger("oktimas.llm_beginner")


def is_llm_beginner_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLM_BEGINNER_AVAILABLE


def llm_beginner_memory_add(text: str, namespace: str = "llm_beginner") -> str:
    """Store a note in the OKTIMAS memory layer under the llm-beginner namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llm_beginner_memory_search(query: str, namespace: str = "llm_beginner", k: int = 3) -> list:
    """Search OKTIMAS memory for llm-beginner notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llm_beginner_get_info() -> dict:
    """Return llm-beginner integration info for discovery/registry."""
    return {
        "name": "llm-beginner",
        "repo": "https://github.com/nndl/llm-beginner",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLM_BEGINNER_AVAILABLE,
        "load_error": _LLM_BEGINNER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llm_beginner_available",
            "llm_beginner_memory_add",
            "llm_beginner_memory_search",
        ],
    }


__all__ = [
    "is_llm_beginner_available",
    "llm_beginner_memory_add",
    "llm_beginner_memory_search",
    "llm_beginner_get_info",
]

if _LLM_BEGINNER_AVAILABLE:
    _logger.info("llm-beginner adapter configured")
else:
    _logger.debug("llm-beginner adapter not configured")
