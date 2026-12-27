"""Zendesk MCP integration for OKTIMAS.

Zendesk MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cookfood/zendesk-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZENDESK_MCP_URL',)
_ZENDESK_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZENDESK_MCP_ENDPOINT = _val
        break
_ZENDESK_MCP_AVAILABLE = bool(_ZENDESK_MCP_ENDPOINT)
_ZENDESK_MCP_IMPORT_ERROR = None if _ZENDESK_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zendesk MCP adapter"
)


_logger = logging.getLogger("oktimas.zendesk_mcp")


def is_zendesk_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZENDESK_MCP_AVAILABLE


def zendesk_mcp_memory_add(text: str, namespace: str = "zendesk_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Zendesk MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zendesk_mcp_memory_search(query: str, namespace: str = "zendesk_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Zendesk MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zendesk_mcp_get_info() -> dict:
    """Return Zendesk MCP integration info for discovery/registry."""
    return {
        "name": "Zendesk MCP",
        "repo": "https://github.com/cookfood/zendesk-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZENDESK_MCP_AVAILABLE,
        "load_error": _ZENDESK_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zendesk_mcp_available",
            "zendesk_mcp_memory_add",
            "zendesk_mcp_memory_search",
        ],
    }


__all__ = [
    "is_zendesk_mcp_available",
    "zendesk_mcp_memory_add",
    "zendesk_mcp_memory_search",
    "zendesk_mcp_get_info",
]

if _ZENDESK_MCP_AVAILABLE:
    _logger.info("Zendesk MCP adapter configured")
else:
    _logger.debug("Zendesk MCP adapter not configured")
