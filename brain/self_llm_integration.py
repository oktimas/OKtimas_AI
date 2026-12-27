"""self-llm integration for OKTIMAS.

self-llm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datawhalechina/self-llm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SELF_LLM_URL',)
_SELF_LLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SELF_LLM_ENDPOINT = _val
        break
_SELF_LLM_AVAILABLE = bool(_SELF_LLM_ENDPOINT)
_SELF_LLM_IMPORT_ERROR = None if _SELF_LLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the self-llm adapter"
)


_logger = logging.getLogger("oktimas.self_llm")


def is_self_llm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SELF_LLM_AVAILABLE


def self_llm_memory_add(text: str, namespace: str = "self_llm") -> str:
    """Store a note in the OKTIMAS memory layer under the self-llm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def self_llm_memory_search(query: str, namespace: str = "self_llm", k: int = 3) -> list:
    """Search OKTIMAS memory for self-llm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def self_llm_get_info() -> dict:
    """Return self-llm integration info for discovery/registry."""
    return {
        "name": "self-llm",
        "repo": "https://github.com/datawhalechina/self-llm",
        "license": "unverified",
        "kind": "adapter",
        "available": _SELF_LLM_AVAILABLE,
        "load_error": _SELF_LLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_self_llm_available",
            "self_llm_memory_add",
            "self_llm_memory_search",
        ],
    }


__all__ = [
    "is_self_llm_available",
    "self_llm_memory_add",
    "self_llm_memory_search",
    "self_llm_get_info",
]

if _SELF_LLM_AVAILABLE:
    _logger.info("self-llm adapter configured")
else:
    _logger.debug("self-llm adapter not configured")
