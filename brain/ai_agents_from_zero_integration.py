"""ai-agents-from-zero integration for OKTIMAS.

ai-agents-from-zero (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/didilili/ai-agents-from-zero

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_AGENTS_FROM_ZERO_URL',)
_AI_AGENTS_FROM_ZERO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_AGENTS_FROM_ZERO_ENDPOINT = _val
        break
_AI_AGENTS_FROM_ZERO_AVAILABLE = bool(_AI_AGENTS_FROM_ZERO_ENDPOINT)
_AI_AGENTS_FROM_ZERO_IMPORT_ERROR = None if _AI_AGENTS_FROM_ZERO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai-agents-from-zero adapter"
)


_logger = logging.getLogger("oktimas.ai_agents_from_zero")


def is_ai_agents_from_zero_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_AGENTS_FROM_ZERO_AVAILABLE


def ai_agents_from_zero_memory_add(text: str, namespace: str = "ai_agents_from_zero") -> str:
    """Store a note in the OKTIMAS memory layer under the ai-agents-from-zero namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_agents_from_zero_memory_search(query: str, namespace: str = "ai_agents_from_zero", k: int = 3) -> list:
    """Search OKTIMAS memory for ai-agents-from-zero notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_agents_from_zero_get_info() -> dict:
    """Return ai-agents-from-zero integration info for discovery/registry."""
    return {
        "name": "ai-agents-from-zero",
        "repo": "https://github.com/didilili/ai-agents-from-zero",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_AGENTS_FROM_ZERO_AVAILABLE,
        "load_error": _AI_AGENTS_FROM_ZERO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_agents_from_zero_available",
            "ai_agents_from_zero_memory_add",
            "ai_agents_from_zero_memory_search",
        ],
    }


__all__ = [
    "is_ai_agents_from_zero_available",
    "ai_agents_from_zero_memory_add",
    "ai_agents_from_zero_memory_search",
    "ai_agents_from_zero_get_info",
]

if _AI_AGENTS_FROM_ZERO_AVAILABLE:
    _logger.info("ai-agents-from-zero adapter configured")
else:
    _logger.debug("ai-agents-from-zero adapter not configured")
