"""Hermes Agent Team integration for OKTIMAS.

Hermes Agent Team (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/linke-ai/hermes-agent-team

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HERMES_AGENT_TEAM_URL',)
_HERMES_AGENT_TEAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HERMES_AGENT_TEAM_ENDPOINT = _val
        break
_HERMES_AGENT_TEAM_AVAILABLE = bool(_HERMES_AGENT_TEAM_ENDPOINT)
_HERMES_AGENT_TEAM_IMPORT_ERROR = None if _HERMES_AGENT_TEAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hermes Agent Team adapter"
)


_logger = logging.getLogger("oktimas.hermes_agent_team")


def is_hermes_agent_team_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HERMES_AGENT_TEAM_AVAILABLE


def hermes_agent_team_memory_add(text: str, namespace: str = "hermes_agent_team") -> str:
    """Store a note in the OKTIMAS memory layer under the Hermes Agent Team namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hermes_agent_team_memory_search(query: str, namespace: str = "hermes_agent_team", k: int = 3) -> list:
    """Search OKTIMAS memory for Hermes Agent Team notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hermes_agent_team_get_info() -> dict:
    """Return Hermes Agent Team integration info for discovery/registry."""
    return {
        "name": "Hermes Agent Team",
        "repo": "https://github.com/linke-ai/hermes-agent-team",
        "license": "unverified",
        "kind": "adapter",
        "available": _HERMES_AGENT_TEAM_AVAILABLE,
        "load_error": _HERMES_AGENT_TEAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hermes_agent_team_available",
            "hermes_agent_team_memory_add",
            "hermes_agent_team_memory_search",
        ],
    }


__all__ = [
    "is_hermes_agent_team_available",
    "hermes_agent_team_memory_add",
    "hermes_agent_team_memory_search",
    "hermes_agent_team_get_info",
]

if _HERMES_AGENT_TEAM_AVAILABLE:
    _logger.info("Hermes Agent Team adapter configured")
else:
    _logger.debug("Hermes Agent Team adapter not configured")
