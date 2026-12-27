"""Agent Protocol integration for OKTIMAS.

Agent Protocol (unverified) [223] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agi-inc/agent-protocol

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_PROTOCOL_URL',)
_AGENT_PROTOCOL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_PROTOCOL_ENDPOINT = _val
        break
_AGENT_PROTOCOL_AVAILABLE = bool(_AGENT_PROTOCOL_ENDPOINT)
_AGENT_PROTOCOL_IMPORT_ERROR = None if _AGENT_PROTOCOL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agent Protocol adapter"
)


_logger = logging.getLogger("oktimas.agent_protocol")


def is_agent_protocol_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_PROTOCOL_AVAILABLE


def agent_protocol_memory_add(text: str, namespace: str = "agent_protocol") -> str:
    """Store a note in the OKTIMAS memory layer under the Agent Protocol namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_protocol_memory_search(query: str, namespace: str = "agent_protocol", k: int = 3) -> list:
    """Search OKTIMAS memory for Agent Protocol notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_protocol_get_info() -> dict:
    """Return Agent Protocol integration info for discovery/registry."""
    return {
        "name": "Agent Protocol",
        "repo": "https://github.com/agi-inc/agent-protocol",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_PROTOCOL_AVAILABLE,
        "load_error": _AGENT_PROTOCOL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_protocol_available",
            "agent_protocol_memory_add",
            "agent_protocol_memory_search",
        ],
    }


__all__ = [
    "is_agent_protocol_available",
    "agent_protocol_memory_add",
    "agent_protocol_memory_search",
    "agent_protocol_get_info",
]

if _AGENT_PROTOCOL_AVAILABLE:
    _logger.info("Agent Protocol adapter configured")
else:
    _logger.debug("Agent Protocol adapter not configured")
