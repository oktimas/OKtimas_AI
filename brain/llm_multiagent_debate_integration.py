"""llm multiagent debate integration for OKTIMAS.

llm multiagent debate (unverified) [17] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/composable-models/llm_multiagent_debate

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLM_MULTIAGENT_DEBATE_URL',)
_LLM_MULTIAGENT_DEBATE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLM_MULTIAGENT_DEBATE_ENDPOINT = _val
        break
_LLM_MULTIAGENT_DEBATE_AVAILABLE = bool(_LLM_MULTIAGENT_DEBATE_ENDPOINT)
_LLM_MULTIAGENT_DEBATE_IMPORT_ERROR = None if _LLM_MULTIAGENT_DEBATE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the llm multiagent debate adapter"
)


_logger = logging.getLogger("oktimas.llm_multiagent_debate")


def is_llm_multiagent_debate_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLM_MULTIAGENT_DEBATE_AVAILABLE


def llm_multiagent_debate_memory_add(text: str, namespace: str = "llm_multiagent_debate") -> str:
    """Store a note in the OKTIMAS memory layer under the llm multiagent debate namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llm_multiagent_debate_memory_search(query: str, namespace: str = "llm_multiagent_debate", k: int = 3) -> list:
    """Search OKTIMAS memory for llm multiagent debate notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llm_multiagent_debate_get_info() -> dict:
    """Return llm multiagent debate integration info for discovery/registry."""
    return {
        "name": "llm multiagent debate",
        "repo": "https://github.com/composable-models/llm_multiagent_debate",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLM_MULTIAGENT_DEBATE_AVAILABLE,
        "load_error": _LLM_MULTIAGENT_DEBATE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llm_multiagent_debate_available",
            "llm_multiagent_debate_memory_add",
            "llm_multiagent_debate_memory_search",
        ],
    }


__all__ = [
    "is_llm_multiagent_debate_available",
    "llm_multiagent_debate_memory_add",
    "llm_multiagent_debate_memory_search",
    "llm_multiagent_debate_get_info",
]

if _LLM_MULTIAGENT_DEBATE_AVAILABLE:
    _logger.info("llm multiagent debate adapter configured")
else:
    _logger.debug("llm multiagent debate adapter not configured")
