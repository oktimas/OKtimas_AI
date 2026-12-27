"""Tavily MCP integration for OKTIMAS.

Tavily MCP (unverified) [602] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tavily-ai/tavily-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TAVILY_MCP_URL',)
_TAVILY_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TAVILY_MCP_ENDPOINT = _val
        break
_TAVILY_MCP_AVAILABLE = bool(_TAVILY_MCP_ENDPOINT)
_TAVILY_MCP_IMPORT_ERROR = None if _TAVILY_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Tavily MCP adapter"
)


_logger = logging.getLogger("oktimas.tavily_mcp")


def is_tavily_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TAVILY_MCP_AVAILABLE


def tavily_mcp_memory_add(text: str, namespace: str = "tavily_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Tavily MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tavily_mcp_memory_search(query: str, namespace: str = "tavily_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Tavily MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tavily_mcp_get_info() -> dict:
    """Return Tavily MCP integration info for discovery/registry."""
    return {
        "name": "Tavily MCP",
        "repo": "https://github.com/tavily-ai/tavily-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _TAVILY_MCP_AVAILABLE,
        "load_error": _TAVILY_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tavily_mcp_available",
            "tavily_mcp_memory_add",
            "tavily_mcp_memory_search",
        ],
    }


__all__ = [
    "is_tavily_mcp_available",
    "tavily_mcp_memory_add",
    "tavily_mcp_memory_search",
    "tavily_mcp_get_info",
]

if _TAVILY_MCP_AVAILABLE:
    _logger.info("Tavily MCP adapter configured")
else:
    _logger.debug("Tavily MCP adapter not configured")
