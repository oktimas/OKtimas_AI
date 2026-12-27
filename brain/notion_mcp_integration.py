"""Notion MCP Server integration for OKTIMAS.

Notion MCP Server (MIT) [B136] — optional Python package bridge with OKTIMAS memory.
https://github.com/makenotion/notion-mcp-server

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NOTION_MCP_AVAILABLE = False
_NOTION_MCP_IMPORT_ERROR = None
try:
    import notion_client  # type: ignore
    _NOTION_MCP_AVAILABLE = True
    _NOTION_MCP_IMPORT_ERROR = None
except Exception as exc:
    _NOTION_MCP_AVAILABLE = False
    _NOTION_MCP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.notion_mcp")
_ENV_REQUIRED = ('NOTION_TOKEN',)


def is_notion_mcp_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NOTION_MCP_AVAILABLE


def notion_mcp_memory_add(text: str, namespace: str = "notion_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Notion MCP Server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def notion_mcp_memory_search(query: str, namespace: str = "notion_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Notion MCP Server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def notion_mcp_get_info() -> dict:
    """Return Notion MCP Server integration info for discovery/registry."""
    info = {
        "name": "Notion MCP Server",
        "repo": "https://github.com/makenotion/notion-mcp-server",
        "license": "MIT",
        "package": "notion-client",
        "available": _NOTION_MCP_AVAILABLE,
        "load_error": _NOTION_MCP_IMPORT_ERROR,
        "capabilities": [
            "is_notion_mcp_available",
            "notion_mcp_memory_add",
            "notion_mcp_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_notion_mcp_available",
    "notion_mcp_memory_add",
    "notion_mcp_memory_search",
    "notion_mcp_get_info",
]

if _NOTION_MCP_AVAILABLE:
    _logger.info("Notion MCP Server integration loaded")
else:
    _logger.debug("Notion MCP Server not available - no-op bridge")
