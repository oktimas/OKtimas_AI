"""Agent Network Protocol integration for OKTIMAS.

Agent Network Protocol (unverified) [219] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agent-network-protocol/AgentNetworkProtocol

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_NETWORK_PROTOCOL_URL',)
_AGENT_NETWORK_PROTOCOL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_NETWORK_PROTOCOL_ENDPOINT = _val
        break
_AGENT_NETWORK_PROTOCOL_AVAILABLE = bool(_AGENT_NETWORK_PROTOCOL_ENDPOINT)
_AGENT_NETWORK_PROTOCOL_IMPORT_ERROR = None if _AGENT_NETWORK_PROTOCOL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agent Network Protocol adapter"
)


_logger = logging.getLogger("oktimas.agent_network_protocol")


def is_agent_network_protocol_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_NETWORK_PROTOCOL_AVAILABLE


def agent_network_protocol_memory_add(text: str, namespace: str = "agent_network_protocol") -> str:
    """Store a note in the OKTIMAS memory layer under the Agent Network Protocol namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_network_protocol_memory_search(query: str, namespace: str = "agent_network_protocol", k: int = 3) -> list:
    """Search OKTIMAS memory for Agent Network Protocol notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_network_protocol_get_info() -> dict:
    """Return Agent Network Protocol integration info for discovery/registry."""
    return {
        "name": "Agent Network Protocol",
        "repo": "https://github.com/agent-network-protocol/AgentNetworkProtocol",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_NETWORK_PROTOCOL_AVAILABLE,
        "load_error": _AGENT_NETWORK_PROTOCOL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_network_protocol_available",
            "agent_network_protocol_memory_add",
            "agent_network_protocol_memory_search",
        ],
    }


__all__ = [
    "is_agent_network_protocol_available",
    "agent_network_protocol_memory_add",
    "agent_network_protocol_memory_search",
    "agent_network_protocol_get_info",
]

if _AGENT_NETWORK_PROTOCOL_AVAILABLE:
    _logger.info("Agent Network Protocol adapter configured")
else:
    _logger.debug("Agent Network Protocol adapter not configured")
