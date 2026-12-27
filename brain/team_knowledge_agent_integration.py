"""Team-Knowledge-Agent integration for OKTIMAS.

Team-Knowledge-Agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coleam00/team-knowledge-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TEAM_KNOWLEDGE_AGENT_URL',)
_TEAM_KNOWLEDGE_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TEAM_KNOWLEDGE_AGENT_ENDPOINT = _val
        break
_TEAM_KNOWLEDGE_AGENT_AVAILABLE = bool(_TEAM_KNOWLEDGE_AGENT_ENDPOINT)
_TEAM_KNOWLEDGE_AGENT_IMPORT_ERROR = None if _TEAM_KNOWLEDGE_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Team-Knowledge-Agent adapter"
)


_logger = logging.getLogger("oktimas.team_knowledge_agent")


def is_team_knowledge_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TEAM_KNOWLEDGE_AGENT_AVAILABLE


def team_knowledge_agent_memory_add(text: str, namespace: str = "team_knowledge_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the Team-Knowledge-Agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def team_knowledge_agent_memory_search(query: str, namespace: str = "team_knowledge_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for Team-Knowledge-Agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def team_knowledge_agent_get_info() -> dict:
    """Return Team-Knowledge-Agent integration info for discovery/registry."""
    return {
        "name": "Team-Knowledge-Agent",
        "repo": "https://github.com/coleam00/team-knowledge-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _TEAM_KNOWLEDGE_AGENT_AVAILABLE,
        "load_error": _TEAM_KNOWLEDGE_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_team_knowledge_agent_available",
            "team_knowledge_agent_memory_add",
            "team_knowledge_agent_memory_search",
        ],
    }


__all__ = [
    "is_team_knowledge_agent_available",
    "team_knowledge_agent_memory_add",
    "team_knowledge_agent_memory_search",
    "team_knowledge_agent_get_info",
]

if _TEAM_KNOWLEDGE_AGENT_AVAILABLE:
    _logger.info("Team-Knowledge-Agent adapter configured")
else:
    _logger.debug("Team-Knowledge-Agent adapter not configured")
