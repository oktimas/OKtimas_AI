"""ai-cfo-skill integration for OKTIMAS.

ai-cfo-skill (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kalimullah044/ai-cfo-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_CFO_SKILL_URL',)
_AI_CFO_SKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_CFO_SKILL_ENDPOINT = _val
        break
_AI_CFO_SKILL_AVAILABLE = bool(_AI_CFO_SKILL_ENDPOINT)
_AI_CFO_SKILL_IMPORT_ERROR = None if _AI_CFO_SKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai-cfo-skill adapter"
)


_logger = logging.getLogger("oktimas.ai_cfo_skill")


def is_ai_cfo_skill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_CFO_SKILL_AVAILABLE


def ai_cfo_skill_memory_add(text: str, namespace: str = "ai_cfo_skill") -> str:
    """Store a note in the OKTIMAS memory layer under the ai-cfo-skill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_cfo_skill_memory_search(query: str, namespace: str = "ai_cfo_skill", k: int = 3) -> list:
    """Search OKTIMAS memory for ai-cfo-skill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_cfo_skill_get_info() -> dict:
    """Return ai-cfo-skill integration info for discovery/registry."""
    return {
        "name": "ai-cfo-skill",
        "repo": "https://github.com/kalimullah044/ai-cfo-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_CFO_SKILL_AVAILABLE,
        "load_error": _AI_CFO_SKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_cfo_skill_available",
            "ai_cfo_skill_memory_add",
            "ai_cfo_skill_memory_search",
        ],
    }


__all__ = [
    "is_ai_cfo_skill_available",
    "ai_cfo_skill_memory_add",
    "ai_cfo_skill_memory_search",
    "ai_cfo_skill_get_info",
]

if _AI_CFO_SKILL_AVAILABLE:
    _logger.info("ai-cfo-skill adapter configured")
else:
    _logger.debug("ai-cfo-skill adapter not configured")
