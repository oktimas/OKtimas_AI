"""agent-skills integration for OKTIMAS.

agent-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tech-leads-club/agent-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_SKILLS_URL',)
_AGENT_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_SKILLS_ENDPOINT = _val
        break
_AGENT_SKILLS_AVAILABLE = bool(_AGENT_SKILLS_ENDPOINT)
_AGENT_SKILLS_IMPORT_ERROR = None if _AGENT_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agent-skills adapter"
)


_logger = logging.getLogger("oktimas.agent_skills")


def is_agent_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_SKILLS_AVAILABLE


def agent_skills_memory_add(text: str, namespace: str = "agent_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the agent-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_skills_memory_search(query: str, namespace: str = "agent_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for agent-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_skills_get_info() -> dict:
    """Return agent-skills integration info for discovery/registry."""
    return {
        "name": "agent-skills",
        "repo": "https://github.com/tech-leads-club/agent-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_SKILLS_AVAILABLE,
        "load_error": _AGENT_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_skills_available",
            "agent_skills_memory_add",
            "agent_skills_memory_search",
        ],
    }


__all__ = [
    "is_agent_skills_available",
    "agent_skills_memory_add",
    "agent_skills_memory_search",
    "agent_skills_get_info",
]

if _AGENT_SKILLS_AVAILABLE:
    _logger.info("agent-skills adapter configured")
else:
    _logger.debug("agent-skills adapter not configured")
