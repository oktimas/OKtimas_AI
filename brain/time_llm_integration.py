"""Time-LLM integration for OKTIMAS.

Time-LLM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kimmeen/time-llm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TIME_LLM_URL',)
_TIME_LLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TIME_LLM_ENDPOINT = _val
        break
_TIME_LLM_AVAILABLE = bool(_TIME_LLM_ENDPOINT)
_TIME_LLM_IMPORT_ERROR = None if _TIME_LLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Time-LLM adapter"
)


_logger = logging.getLogger("oktimas.time_llm")


def is_time_llm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TIME_LLM_AVAILABLE


def time_llm_memory_add(text: str, namespace: str = "time_llm") -> str:
    """Store a note in the OKTIMAS memory layer under the Time-LLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def time_llm_memory_search(query: str, namespace: str = "time_llm", k: int = 3) -> list:
    """Search OKTIMAS memory for Time-LLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def time_llm_get_info() -> dict:
    """Return Time-LLM integration info for discovery/registry."""
    return {
        "name": "Time-LLM",
        "repo": "https://github.com/kimmeen/time-llm",
        "license": "unverified",
        "kind": "adapter",
        "available": _TIME_LLM_AVAILABLE,
        "load_error": _TIME_LLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_time_llm_available",
            "time_llm_memory_add",
            "time_llm_memory_search",
        ],
    }


__all__ = [
    "is_time_llm_available",
    "time_llm_memory_add",
    "time_llm_memory_search",
    "time_llm_get_info",
]

if _TIME_LLM_AVAILABLE:
    _logger.info("Time-LLM adapter configured")
else:
    _logger.debug("Time-LLM adapter not configured")
