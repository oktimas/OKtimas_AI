"""PEAT-LLM4LCR integration for OKTIMAS.

PEAT-LLM4LCR (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hongbin-xiao/peat-llm4lcr-tool

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PEAT_LLM4LCR_URL',)
_PEAT_LLM4LCR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PEAT_LLM4LCR_ENDPOINT = _val
        break
_PEAT_LLM4LCR_AVAILABLE = bool(_PEAT_LLM4LCR_ENDPOINT)
_PEAT_LLM4LCR_IMPORT_ERROR = None if _PEAT_LLM4LCR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PEAT-LLM4LCR adapter"
)


_logger = logging.getLogger("oktimas.peat_llm4lcr")


def is_peat_llm4lcr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PEAT_LLM4LCR_AVAILABLE


def peat_llm4lcr_memory_add(text: str, namespace: str = "peat_llm4lcr") -> str:
    """Store a note in the OKTIMAS memory layer under the PEAT-LLM4LCR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def peat_llm4lcr_memory_search(query: str, namespace: str = "peat_llm4lcr", k: int = 3) -> list:
    """Search OKTIMAS memory for PEAT-LLM4LCR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def peat_llm4lcr_get_info() -> dict:
    """Return PEAT-LLM4LCR integration info for discovery/registry."""
    return {
        "name": "PEAT-LLM4LCR",
        "repo": "https://github.com/hongbin-xiao/peat-llm4lcr-tool",
        "license": "unverified",
        "kind": "adapter",
        "available": _PEAT_LLM4LCR_AVAILABLE,
        "load_error": _PEAT_LLM4LCR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_peat_llm4lcr_available",
            "peat_llm4lcr_memory_add",
            "peat_llm4lcr_memory_search",
        ],
    }


__all__ = [
    "is_peat_llm4lcr_available",
    "peat_llm4lcr_memory_add",
    "peat_llm4lcr_memory_search",
    "peat_llm4lcr_get_info",
]

if _PEAT_LLM4LCR_AVAILABLE:
    _logger.info("PEAT-LLM4LCR adapter configured")
else:
    _logger.debug("PEAT-LLM4LCR adapter not configured")
