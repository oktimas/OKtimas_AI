"""Confluence MCP integration for OKTIMAS.

Confluence MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zereight/confluence-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CONFLUENCE_MCP_URL',)
_CONFLUENCE_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONFLUENCE_MCP_ENDPOINT = _val
        break
_CONFLUENCE_MCP_AVAILABLE = bool(_CONFLUENCE_MCP_ENDPOINT)
_CONFLUENCE_MCP_IMPORT_ERROR = None if _CONFLUENCE_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Confluence MCP adapter"
)


_logger = logging.getLogger("oktimas.confluence_mcp")


def is_confluence_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONFLUENCE_MCP_AVAILABLE


def confluence_mcp_memory_add(text: str, namespace: str = "confluence_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Confluence MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def confluence_mcp_memory_search(query: str, namespace: str = "confluence_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Confluence MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def confluence_mcp_get_info() -> dict:
    """Return Confluence MCP integration info for discovery/registry."""
    return {
        "name": "Confluence MCP",
        "repo": "https://github.com/zereight/confluence-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONFLUENCE_MCP_AVAILABLE,
        "load_error": _CONFLUENCE_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_confluence_mcp_available",
            "confluence_mcp_memory_add",
            "confluence_mcp_memory_search",
        ],
    }


__all__ = [
    "is_confluence_mcp_available",
    "confluence_mcp_memory_add",
    "confluence_mcp_memory_search",
    "confluence_mcp_get_info",
]

if _CONFLUENCE_MCP_AVAILABLE:
    _logger.info("Confluence MCP adapter configured")
else:
    _logger.debug("Confluence MCP adapter not configured")
