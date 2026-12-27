"""happy-llm integration for OKTIMAS.

happy-llm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datawhalechina/happy-llm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HAPPY_LLM_URL',)
_HAPPY_LLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HAPPY_LLM_ENDPOINT = _val
        break
_HAPPY_LLM_AVAILABLE = bool(_HAPPY_LLM_ENDPOINT)
_HAPPY_LLM_IMPORT_ERROR = None if _HAPPY_LLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the happy-llm adapter"
)


_logger = logging.getLogger("oktimas.happy_llm")


def is_happy_llm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HAPPY_LLM_AVAILABLE


def happy_llm_memory_add(text: str, namespace: str = "happy_llm") -> str:
    """Store a note in the OKTIMAS memory layer under the happy-llm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def happy_llm_memory_search(query: str, namespace: str = "happy_llm", k: int = 3) -> list:
    """Search OKTIMAS memory for happy-llm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def happy_llm_get_info() -> dict:
    """Return happy-llm integration info for discovery/registry."""
    return {
        "name": "happy-llm",
        "repo": "https://github.com/datawhalechina/happy-llm",
        "license": "unverified",
        "kind": "adapter",
        "available": _HAPPY_LLM_AVAILABLE,
        "load_error": _HAPPY_LLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_happy_llm_available",
            "happy_llm_memory_add",
            "happy_llm_memory_search",
        ],
    }


__all__ = [
    "is_happy_llm_available",
    "happy_llm_memory_add",
    "happy_llm_memory_search",
    "happy_llm_get_info",
]

if _HAPPY_LLM_AVAILABLE:
    _logger.info("happy-llm adapter configured")
else:
    _logger.debug("happy-llm adapter not configured")
