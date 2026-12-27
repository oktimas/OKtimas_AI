"""WhatsApp MCP integration for OKTIMAS.

WhatsApp MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lharries/whatsapp-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WHATSAPP_MCP_URL',)
_WHATSAPP_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WHATSAPP_MCP_ENDPOINT = _val
        break
_WHATSAPP_MCP_AVAILABLE = bool(_WHATSAPP_MCP_ENDPOINT)
_WHATSAPP_MCP_IMPORT_ERROR = None if _WHATSAPP_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WhatsApp MCP adapter"
)


_logger = logging.getLogger("oktimas.whatsapp_mcp")


def is_whatsapp_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WHATSAPP_MCP_AVAILABLE


def whatsapp_mcp_memory_add(text: str, namespace: str = "whatsapp_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the WhatsApp MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def whatsapp_mcp_memory_search(query: str, namespace: str = "whatsapp_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for WhatsApp MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def whatsapp_mcp_get_info() -> dict:
    """Return WhatsApp MCP integration info for discovery/registry."""
    return {
        "name": "WhatsApp MCP",
        "repo": "https://github.com/lharries/whatsapp-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _WHATSAPP_MCP_AVAILABLE,
        "load_error": _WHATSAPP_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_whatsapp_mcp_available",
            "whatsapp_mcp_memory_add",
            "whatsapp_mcp_memory_search",
        ],
    }


__all__ = [
    "is_whatsapp_mcp_available",
    "whatsapp_mcp_memory_add",
    "whatsapp_mcp_memory_search",
    "whatsapp_mcp_get_info",
]

if _WHATSAPP_MCP_AVAILABLE:
    _logger.info("WhatsApp MCP adapter configured")
else:
    _logger.debug("WhatsApp MCP adapter not configured")
