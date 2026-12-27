"""Agent-Skills-for-Context-Engineering integration for OKTIMAS.

Agent-Skills-for-Context-Engineering (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_SKILLS_FOR_CONTEXT_ENGINEERING_URL',)
_AGENT_SKILLS_FOR_CONTEXT_ENGINEERING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_SKILLS_FOR_CONTEXT_ENGINEERING_ENDPOINT = _val
        break
_AGENT_SKILLS_FOR_CONTEXT_ENGINEERING_AVAILABLE = bool(_AGENT_SKILLS_FOR_CONTEXT_ENGINEERING_ENDPOINT)
_AGENT_SKILLS_FOR_CONTEXT_ENGINEERING_IMPORT_ERROR = None if _AGENT_SKILLS_FOR_CONTEXT_ENGINEERING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agent-Skills-for-Context-Engineering adapter"
)


_logger = logging.getLogger("oktimas.agent_skills_for_context_engineering")


def is_agent_skills_for_context_engineering_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_SKILLS_FOR_CONTEXT_ENGINEERING_AVAILABLE


def agent_skills_for_context_engineering_memory_add(text: str, namespace: str = "agent_skills_for_context_engineering") -> str:
    """Store a note in the OKTIMAS memory layer under the Agent-Skills-for-Context-Engineering namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_skills_for_context_engineering_memory_search(query: str, namespace: str = "agent_skills_for_context_engineering", k: int = 3) -> list:
    """Search OKTIMAS memory for Agent-Skills-for-Context-Engineering notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_skills_for_context_engineering_get_info() -> dict:
    """Return Agent-Skills-for-Context-Engineering integration info for discovery/registry."""
    return {
        "name": "Agent-Skills-for-Context-Engineering",
        "repo": "https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_SKILLS_FOR_CONTEXT_ENGINEERING_AVAILABLE,
        "load_error": _AGENT_SKILLS_FOR_CONTEXT_ENGINEERING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_skills_for_context_engineering_available",
            "agent_skills_for_context_engineering_memory_add",
            "agent_skills_for_context_engineering_memory_search",
        ],
    }


__all__ = [
    "is_agent_skills_for_context_engineering_available",
    "agent_skills_for_context_engineering_memory_add",
    "agent_skills_for_context_engineering_memory_search",
    "agent_skills_for_context_engineering_get_info",
]

if _AGENT_SKILLS_FOR_CONTEXT_ENGINEERING_AVAILABLE:
    _logger.info("Agent-Skills-for-Context-Engineering adapter configured")
else:
    _logger.debug("Agent-Skills-for-Context-Engineering adapter not configured")
