"""Agent-E integration for OKTIMAS.

Agent-E (unverified) [16] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EmergenceAI/Agent-E

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_E_URL',)
_AGENT_E_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_E_ENDPOINT = _val
        break
_AGENT_E_AVAILABLE = bool(_AGENT_E_ENDPOINT)
_AGENT_E_IMPORT_ERROR = None if _AGENT_E_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agent-E adapter"
)


_logger = logging.getLogger("oktimas.agent_e")


def is_agent_e_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_E_AVAILABLE


def agent_e_memory_add(text: str, namespace: str = "agent_e") -> str:
    """Store a note in the OKTIMAS memory layer under the Agent-E namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_e_memory_search(query: str, namespace: str = "agent_e", k: int = 3) -> list:
    """Search OKTIMAS memory for Agent-E notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_e_get_info() -> dict:
    """Return Agent-E integration info for discovery/registry."""
    return {
        "name": "Agent-E",
        "repo": "https://github.com/EmergenceAI/Agent-E",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_E_AVAILABLE,
        "load_error": _AGENT_E_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_e_available",
            "agent_e_memory_add",
            "agent_e_memory_search",
        ],
    }


__all__ = [
    "is_agent_e_available",
    "agent_e_memory_add",
    "agent_e_memory_search",
    "agent_e_get_info",
]

if _AGENT_E_AVAILABLE:
    _logger.info("Agent-E adapter configured")
else:
    _logger.debug("Agent-E adapter not configured")
