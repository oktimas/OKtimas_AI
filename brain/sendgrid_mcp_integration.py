"""SendGrid MCP integration for OKTIMAS.

SendGrid MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/garoth/sendgrid-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SENDGRID_MCP_URL',)
_SENDGRID_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SENDGRID_MCP_ENDPOINT = _val
        break
_SENDGRID_MCP_AVAILABLE = bool(_SENDGRID_MCP_ENDPOINT)
_SENDGRID_MCP_IMPORT_ERROR = None if _SENDGRID_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SendGrid MCP adapter"
)


_logger = logging.getLogger("oktimas.sendgrid_mcp")


def is_sendgrid_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SENDGRID_MCP_AVAILABLE


def sendgrid_mcp_memory_add(text: str, namespace: str = "sendgrid_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the SendGrid MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sendgrid_mcp_memory_search(query: str, namespace: str = "sendgrid_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for SendGrid MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sendgrid_mcp_get_info() -> dict:
    """Return SendGrid MCP integration info for discovery/registry."""
    return {
        "name": "SendGrid MCP",
        "repo": "https://github.com/garoth/sendgrid-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SENDGRID_MCP_AVAILABLE,
        "load_error": _SENDGRID_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sendgrid_mcp_available",
            "sendgrid_mcp_memory_add",
            "sendgrid_mcp_memory_search",
        ],
    }


__all__ = [
    "is_sendgrid_mcp_available",
    "sendgrid_mcp_memory_add",
    "sendgrid_mcp_memory_search",
    "sendgrid_mcp_get_info",
]

if _SENDGRID_MCP_AVAILABLE:
    _logger.info("SendGrid MCP adapter configured")
else:
    _logger.debug("SendGrid MCP adapter not configured")
