"""GitHub MCP Server integration for OKTIMAS.

GitHub MCP Server (MIT) [B123] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/github/github-mcp-server

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GITHUB_MCP_TOKEN',)
_GITHUB_MCP_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GITHUB_MCP_SERVER_ENDPOINT = _val
        break
_GITHUB_MCP_SERVER_AVAILABLE = bool(_GITHUB_MCP_SERVER_ENDPOINT)
_GITHUB_MCP_SERVER_IMPORT_ERROR = None if _GITHUB_MCP_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GitHub MCP Server adapter"
)


_logger = logging.getLogger("oktimas.github_mcp_server")


def is_github_mcp_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GITHUB_MCP_SERVER_AVAILABLE


def github_mcp_server_memory_add(text: str, namespace: str = "github_mcp_server") -> str:
    """Store a note in the OKTIMAS memory layer under the GitHub MCP Server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def github_mcp_server_memory_search(query: str, namespace: str = "github_mcp_server", k: int = 3) -> list:
    """Search OKTIMAS memory for GitHub MCP Server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def github_mcp_server_get_info() -> dict:
    """Return GitHub MCP Server integration info for discovery/registry."""
    return {
        "name": "GitHub MCP Server",
        "repo": "https://github.com/github/github-mcp-server",
        "license": "MIT",
        "kind": "adapter",
        "available": _GITHUB_MCP_SERVER_AVAILABLE,
        "load_error": _GITHUB_MCP_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_github_mcp_server_available",
            "github_mcp_server_memory_add",
            "github_mcp_server_memory_search",
        ],
    }


__all__ = [
    "is_github_mcp_server_available",
    "github_mcp_server_memory_add",
    "github_mcp_server_memory_search",
    "github_mcp_server_get_info",
]

if _GITHUB_MCP_SERVER_AVAILABLE:
    _logger.info("GitHub MCP Server adapter configured")
else:
    _logger.debug("GitHub MCP Server adapter not configured")
