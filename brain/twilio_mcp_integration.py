"""Twilio MCP integration for OKTIMAS.

Twilio MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/outboundani/twilio-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TWILIO_MCP_URL',)
_TWILIO_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TWILIO_MCP_ENDPOINT = _val
        break
_TWILIO_MCP_AVAILABLE = bool(_TWILIO_MCP_ENDPOINT)
_TWILIO_MCP_IMPORT_ERROR = None if _TWILIO_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Twilio MCP adapter"
)


_logger = logging.getLogger("oktimas.twilio_mcp")


def is_twilio_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TWILIO_MCP_AVAILABLE


def twilio_mcp_memory_add(text: str, namespace: str = "twilio_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Twilio MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def twilio_mcp_memory_search(query: str, namespace: str = "twilio_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Twilio MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def twilio_mcp_get_info() -> dict:
    """Return Twilio MCP integration info for discovery/registry."""
    return {
        "name": "Twilio MCP",
        "repo": "https://github.com/outboundani/twilio-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _TWILIO_MCP_AVAILABLE,
        "load_error": _TWILIO_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_twilio_mcp_available",
            "twilio_mcp_memory_add",
            "twilio_mcp_memory_search",
        ],
    }


__all__ = [
    "is_twilio_mcp_available",
    "twilio_mcp_memory_add",
    "twilio_mcp_memory_search",
    "twilio_mcp_get_info",
]

if _TWILIO_MCP_AVAILABLE:
    _logger.info("Twilio MCP adapter configured")
else:
    _logger.debug("Twilio MCP adapter not configured")
