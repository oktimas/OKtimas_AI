"""llm-action integration for OKTIMAS.

llm-action (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/liguodongiot/llm-action

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLM_ACTION_URL',)
_LLM_ACTION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLM_ACTION_ENDPOINT = _val
        break
_LLM_ACTION_AVAILABLE = bool(_LLM_ACTION_ENDPOINT)
_LLM_ACTION_IMPORT_ERROR = None if _LLM_ACTION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the llm-action adapter"
)


_logger = logging.getLogger("oktimas.llm_action")


def is_llm_action_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLM_ACTION_AVAILABLE


def llm_action_memory_add(text: str, namespace: str = "llm_action") -> str:
    """Store a note in the OKTIMAS memory layer under the llm-action namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llm_action_memory_search(query: str, namespace: str = "llm_action", k: int = 3) -> list:
    """Search OKTIMAS memory for llm-action notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llm_action_get_info() -> dict:
    """Return llm-action integration info for discovery/registry."""
    return {
        "name": "llm-action",
        "repo": "https://github.com/liguodongiot/llm-action",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLM_ACTION_AVAILABLE,
        "load_error": _LLM_ACTION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llm_action_available",
            "llm_action_memory_add",
            "llm_action_memory_search",
        ],
    }


__all__ = [
    "is_llm_action_available",
    "llm_action_memory_add",
    "llm_action_memory_search",
    "llm_action_get_info",
]

if _LLM_ACTION_AVAILABLE:
    _logger.info("llm-action adapter configured")
else:
    _logger.debug("llm-action adapter not configured")
