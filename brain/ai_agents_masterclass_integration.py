"""AI Agents Masterclass integration for OKTIMAS.

AI Agents Masterclass (unverified) [634] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coleam00/ai-agents-masterclass

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_AGENTS_MASTERCLASS_URL',)
_AI_AGENTS_MASTERCLASS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_AGENTS_MASTERCLASS_ENDPOINT = _val
        break
_AI_AGENTS_MASTERCLASS_AVAILABLE = bool(_AI_AGENTS_MASTERCLASS_ENDPOINT)
_AI_AGENTS_MASTERCLASS_IMPORT_ERROR = None if _AI_AGENTS_MASTERCLASS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AI Agents Masterclass adapter"
)


_logger = logging.getLogger("oktimas.ai_agents_masterclass")


def is_ai_agents_masterclass_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_AGENTS_MASTERCLASS_AVAILABLE


def ai_agents_masterclass_memory_add(text: str, namespace: str = "ai_agents_masterclass") -> str:
    """Store a note in the OKTIMAS memory layer under the AI Agents Masterclass namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_agents_masterclass_memory_search(query: str, namespace: str = "ai_agents_masterclass", k: int = 3) -> list:
    """Search OKTIMAS memory for AI Agents Masterclass notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_agents_masterclass_get_info() -> dict:
    """Return AI Agents Masterclass integration info for discovery/registry."""
    return {
        "name": "AI Agents Masterclass",
        "repo": "https://github.com/coleam00/ai-agents-masterclass",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_AGENTS_MASTERCLASS_AVAILABLE,
        "load_error": _AI_AGENTS_MASTERCLASS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_agents_masterclass_available",
            "ai_agents_masterclass_memory_add",
            "ai_agents_masterclass_memory_search",
        ],
    }


__all__ = [
    "is_ai_agents_masterclass_available",
    "ai_agents_masterclass_memory_add",
    "ai_agents_masterclass_memory_search",
    "ai_agents_masterclass_get_info",
]

if _AI_AGENTS_MASTERCLASS_AVAILABLE:
    _logger.info("AI Agents Masterclass adapter configured")
else:
    _logger.debug("AI Agents Masterclass adapter not configured")
