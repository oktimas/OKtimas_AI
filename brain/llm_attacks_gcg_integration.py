"""LLM Attacks (GCG) integration for OKTIMAS.

LLM Attacks (GCG) (unverified) [472] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/llm-attacks/llm-attacks

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLM_ATTACKS_GCG_URL',)
_LLM_ATTACKS_GCG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLM_ATTACKS_GCG_ENDPOINT = _val
        break
_LLM_ATTACKS_GCG_AVAILABLE = bool(_LLM_ATTACKS_GCG_ENDPOINT)
_LLM_ATTACKS_GCG_IMPORT_ERROR = None if _LLM_ATTACKS_GCG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LLM Attacks (GCG) adapter"
)


_logger = logging.getLogger("oktimas.llm_attacks_gcg")


def is_llm_attacks_gcg_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLM_ATTACKS_GCG_AVAILABLE


def llm_attacks_gcg_memory_add(text: str, namespace: str = "llm_attacks_gcg") -> str:
    """Store a note in the OKTIMAS memory layer under the LLM Attacks (GCG) namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llm_attacks_gcg_memory_search(query: str, namespace: str = "llm_attacks_gcg", k: int = 3) -> list:
    """Search OKTIMAS memory for LLM Attacks (GCG) notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llm_attacks_gcg_get_info() -> dict:
    """Return LLM Attacks (GCG) integration info for discovery/registry."""
    return {
        "name": "LLM Attacks (GCG)",
        "repo": "https://github.com/llm-attacks/llm-attacks",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLM_ATTACKS_GCG_AVAILABLE,
        "load_error": _LLM_ATTACKS_GCG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llm_attacks_gcg_available",
            "llm_attacks_gcg_memory_add",
            "llm_attacks_gcg_memory_search",
        ],
    }


__all__ = [
    "is_llm_attacks_gcg_available",
    "llm_attacks_gcg_memory_add",
    "llm_attacks_gcg_memory_search",
    "llm_attacks_gcg_get_info",
]

if _LLM_ATTACKS_GCG_AVAILABLE:
    _logger.info("LLM Attacks (GCG) adapter configured")
else:
    _logger.debug("LLM Attacks (GCG) adapter not configured")
