"""Jira MCP integration for OKTIMAS.

Jira MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nguyenvanduocit/jira-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JIRA_MCP_URL',)
_JIRA_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JIRA_MCP_ENDPOINT = _val
        break
_JIRA_MCP_AVAILABLE = bool(_JIRA_MCP_ENDPOINT)
_JIRA_MCP_IMPORT_ERROR = None if _JIRA_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Jira MCP adapter"
)


_logger = logging.getLogger("oktimas.jira_mcp")


def is_jira_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JIRA_MCP_AVAILABLE


def jira_mcp_memory_add(text: str, namespace: str = "jira_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Jira MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jira_mcp_memory_search(query: str, namespace: str = "jira_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Jira MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jira_mcp_get_info() -> dict:
    """Return Jira MCP integration info for discovery/registry."""
    return {
        "name": "Jira MCP",
        "repo": "https://github.com/nguyenvanduocit/jira-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _JIRA_MCP_AVAILABLE,
        "load_error": _JIRA_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jira_mcp_available",
            "jira_mcp_memory_add",
            "jira_mcp_memory_search",
        ],
    }


__all__ = [
    "is_jira_mcp_available",
    "jira_mcp_memory_add",
    "jira_mcp_memory_search",
    "jira_mcp_get_info",
]

if _JIRA_MCP_AVAILABLE:
    _logger.info("Jira MCP adapter configured")
else:
    _logger.debug("Jira MCP adapter not configured")
