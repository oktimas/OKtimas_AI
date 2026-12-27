"""LLM Engineers Handbook integration for OKTIMAS.

LLM Engineers Handbook (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/packtpublishing/llm-engineers-handbook

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLM_ENGINEERS_HANDBOOK_URL',)
_LLM_ENGINEERS_HANDBOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLM_ENGINEERS_HANDBOOK_ENDPOINT = _val
        break
_LLM_ENGINEERS_HANDBOOK_AVAILABLE = bool(_LLM_ENGINEERS_HANDBOOK_ENDPOINT)
_LLM_ENGINEERS_HANDBOOK_IMPORT_ERROR = None if _LLM_ENGINEERS_HANDBOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LLM Engineers Handbook adapter"
)


_logger = logging.getLogger("oktimas.llm_engineers_handbook")


def is_llm_engineers_handbook_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLM_ENGINEERS_HANDBOOK_AVAILABLE


def llm_engineers_handbook_memory_add(text: str, namespace: str = "llm_engineers_handbook") -> str:
    """Store a note in the OKTIMAS memory layer under the LLM Engineers Handbook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llm_engineers_handbook_memory_search(query: str, namespace: str = "llm_engineers_handbook", k: int = 3) -> list:
    """Search OKTIMAS memory for LLM Engineers Handbook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llm_engineers_handbook_get_info() -> dict:
    """Return LLM Engineers Handbook integration info for discovery/registry."""
    return {
        "name": "LLM Engineers Handbook",
        "repo": "https://github.com/packtpublishing/llm-engineers-handbook",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLM_ENGINEERS_HANDBOOK_AVAILABLE,
        "load_error": _LLM_ENGINEERS_HANDBOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llm_engineers_handbook_available",
            "llm_engineers_handbook_memory_add",
            "llm_engineers_handbook_memory_search",
        ],
    }


__all__ = [
    "is_llm_engineers_handbook_available",
    "llm_engineers_handbook_memory_add",
    "llm_engineers_handbook_memory_search",
    "llm_engineers_handbook_get_info",
]

if _LLM_ENGINEERS_HANDBOOK_AVAILABLE:
    _logger.info("LLM Engineers Handbook adapter configured")
else:
    _logger.debug("LLM Engineers Handbook adapter not configured")
