"""llm-universe integration for OKTIMAS.

llm-universe (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datawhalechina/llm-universe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLM_UNIVERSE_URL',)
_LLM_UNIVERSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLM_UNIVERSE_ENDPOINT = _val
        break
_LLM_UNIVERSE_AVAILABLE = bool(_LLM_UNIVERSE_ENDPOINT)
_LLM_UNIVERSE_IMPORT_ERROR = None if _LLM_UNIVERSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the llm-universe adapter"
)


_logger = logging.getLogger("oktimas.llm_universe")


def is_llm_universe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLM_UNIVERSE_AVAILABLE


def llm_universe_memory_add(text: str, namespace: str = "llm_universe") -> str:
    """Store a note in the OKTIMAS memory layer under the llm-universe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llm_universe_memory_search(query: str, namespace: str = "llm_universe", k: int = 3) -> list:
    """Search OKTIMAS memory for llm-universe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llm_universe_get_info() -> dict:
    """Return llm-universe integration info for discovery/registry."""
    return {
        "name": "llm-universe",
        "repo": "https://github.com/datawhalechina/llm-universe",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLM_UNIVERSE_AVAILABLE,
        "load_error": _LLM_UNIVERSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llm_universe_available",
            "llm_universe_memory_add",
            "llm_universe_memory_search",
        ],
    }


__all__ = [
    "is_llm_universe_available",
    "llm_universe_memory_add",
    "llm_universe_memory_search",
    "llm_universe_get_info",
]

if _LLM_UNIVERSE_AVAILABLE:
    _logger.info("llm-universe adapter configured")
else:
    _logger.debug("llm-universe adapter not configured")
