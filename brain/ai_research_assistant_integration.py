"""ai-research-assistant integration for OKTIMAS.

ai-research-assistant (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lifan0127/ai-research-assistant

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_RESEARCH_ASSISTANT_URL',)
_AI_RESEARCH_ASSISTANT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_RESEARCH_ASSISTANT_ENDPOINT = _val
        break
_AI_RESEARCH_ASSISTANT_AVAILABLE = bool(_AI_RESEARCH_ASSISTANT_ENDPOINT)
_AI_RESEARCH_ASSISTANT_IMPORT_ERROR = None if _AI_RESEARCH_ASSISTANT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai-research-assistant adapter"
)


_logger = logging.getLogger("oktimas.ai_research_assistant")


def is_ai_research_assistant_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_RESEARCH_ASSISTANT_AVAILABLE


def ai_research_assistant_memory_add(text: str, namespace: str = "ai_research_assistant") -> str:
    """Store a note in the OKTIMAS memory layer under the ai-research-assistant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_research_assistant_memory_search(query: str, namespace: str = "ai_research_assistant", k: int = 3) -> list:
    """Search OKTIMAS memory for ai-research-assistant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_research_assistant_get_info() -> dict:
    """Return ai-research-assistant integration info for discovery/registry."""
    return {
        "name": "ai-research-assistant",
        "repo": "https://github.com/lifan0127/ai-research-assistant",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_RESEARCH_ASSISTANT_AVAILABLE,
        "load_error": _AI_RESEARCH_ASSISTANT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_research_assistant_available",
            "ai_research_assistant_memory_add",
            "ai_research_assistant_memory_search",
        ],
    }


__all__ = [
    "is_ai_research_assistant_available",
    "ai_research_assistant_memory_add",
    "ai_research_assistant_memory_search",
    "ai_research_assistant_get_info",
]

if _AI_RESEARCH_ASSISTANT_AVAILABLE:
    _logger.info("ai-research-assistant adapter configured")
else:
    _logger.debug("ai-research-assistant adapter not configured")
