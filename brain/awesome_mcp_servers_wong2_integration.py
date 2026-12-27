"""Awesome MCP Servers (wong2) integration for OKTIMAS.

Awesome MCP Servers (wong2) (unverified) [B144] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wong2/awesome-mcp-servers

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AMS_WONG2_DIR',)
_AWESOME_MCP_SERVERS_WONG2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_MCP_SERVERS_WONG2_ENDPOINT = _val
        break
_AWESOME_MCP_SERVERS_WONG2_AVAILABLE = bool(_AWESOME_MCP_SERVERS_WONG2_ENDPOINT)
_AWESOME_MCP_SERVERS_WONG2_IMPORT_ERROR = None if _AWESOME_MCP_SERVERS_WONG2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Awesome MCP Servers (wong2) adapter"
)


_logger = logging.getLogger("oktimas.awesome_mcp_servers_wong2")


def is_awesome_mcp_servers_wong2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_MCP_SERVERS_WONG2_AVAILABLE


def awesome_mcp_servers_wong2_memory_add(text: str, namespace: str = "awesome_mcp_servers_wong2") -> str:
    """Store a note in the OKTIMAS memory layer under the Awesome MCP Servers (wong2) namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_mcp_servers_wong2_memory_search(query: str, namespace: str = "awesome_mcp_servers_wong2", k: int = 3) -> list:
    """Search OKTIMAS memory for Awesome MCP Servers (wong2) notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_mcp_servers_wong2_get_info() -> dict:
    """Return Awesome MCP Servers (wong2) integration info for discovery/registry."""
    return {
        "name": "Awesome MCP Servers (wong2)",
        "repo": "https://github.com/wong2/awesome-mcp-servers",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_MCP_SERVERS_WONG2_AVAILABLE,
        "load_error": _AWESOME_MCP_SERVERS_WONG2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_mcp_servers_wong2_available",
            "awesome_mcp_servers_wong2_memory_add",
            "awesome_mcp_servers_wong2_memory_search",
        ],
    }


__all__ = [
    "is_awesome_mcp_servers_wong2_available",
    "awesome_mcp_servers_wong2_memory_add",
    "awesome_mcp_servers_wong2_memory_search",
    "awesome_mcp_servers_wong2_get_info",
]

if _AWESOME_MCP_SERVERS_WONG2_AVAILABLE:
    _logger.info("Awesome MCP Servers (wong2) adapter configured")
else:
    _logger.debug("Awesome MCP Servers (wong2) adapter not configured")
