"""MCP Server Chart integration for OKTIMAS.

MCP Server Chart (unverified) [596] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/antvis/mcp-server-chart

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_SERVER_CHART_URL',)
_MCP_SERVER_CHART_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_SERVER_CHART_ENDPOINT = _val
        break
_MCP_SERVER_CHART_AVAILABLE = bool(_MCP_SERVER_CHART_ENDPOINT)
_MCP_SERVER_CHART_IMPORT_ERROR = None if _MCP_SERVER_CHART_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MCP Server Chart adapter"
)


_logger = logging.getLogger("oktimas.mcp_server_chart")


def is_mcp_server_chart_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_SERVER_CHART_AVAILABLE


def mcp_server_chart_memory_add(text: str, namespace: str = "mcp_server_chart") -> str:
    """Store a note in the OKTIMAS memory layer under the MCP Server Chart namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_server_chart_memory_search(query: str, namespace: str = "mcp_server_chart", k: int = 3) -> list:
    """Search OKTIMAS memory for MCP Server Chart notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_server_chart_get_info() -> dict:
    """Return MCP Server Chart integration info for discovery/registry."""
    return {
        "name": "MCP Server Chart",
        "repo": "https://github.com/antvis/mcp-server-chart",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCP_SERVER_CHART_AVAILABLE,
        "load_error": _MCP_SERVER_CHART_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_server_chart_available",
            "mcp_server_chart_memory_add",
            "mcp_server_chart_memory_search",
        ],
    }


__all__ = [
    "is_mcp_server_chart_available",
    "mcp_server_chart_memory_add",
    "mcp_server_chart_memory_search",
    "mcp_server_chart_get_info",
]

if _MCP_SERVER_CHART_AVAILABLE:
    _logger.info("MCP Server Chart adapter configured")
else:
    _logger.debug("MCP Server Chart adapter not configured")
