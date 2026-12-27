"""Google Workspace MCP integration for OKTIMAS.

Google Workspace MCP (unverified) [597] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/taylorwilsdon/google_workspace_mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOOGLE_WORKSPACE_MCP_URL',)
_GOOGLE_WORKSPACE_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOOGLE_WORKSPACE_MCP_ENDPOINT = _val
        break
_GOOGLE_WORKSPACE_MCP_AVAILABLE = bool(_GOOGLE_WORKSPACE_MCP_ENDPOINT)
_GOOGLE_WORKSPACE_MCP_IMPORT_ERROR = None if _GOOGLE_WORKSPACE_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Google Workspace MCP adapter"
)


_logger = logging.getLogger("oktimas.google_workspace_mcp")


def is_google_workspace_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOOGLE_WORKSPACE_MCP_AVAILABLE


def google_workspace_mcp_memory_add(text: str, namespace: str = "google_workspace_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Google Workspace MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def google_workspace_mcp_memory_search(query: str, namespace: str = "google_workspace_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Google Workspace MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def google_workspace_mcp_get_info() -> dict:
    """Return Google Workspace MCP integration info for discovery/registry."""
    return {
        "name": "Google Workspace MCP",
        "repo": "https://github.com/taylorwilsdon/google_workspace_mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOOGLE_WORKSPACE_MCP_AVAILABLE,
        "load_error": _GOOGLE_WORKSPACE_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_google_workspace_mcp_available",
            "google_workspace_mcp_memory_add",
            "google_workspace_mcp_memory_search",
        ],
    }


__all__ = [
    "is_google_workspace_mcp_available",
    "google_workspace_mcp_memory_add",
    "google_workspace_mcp_memory_search",
    "google_workspace_mcp_get_info",
]

if _GOOGLE_WORKSPACE_MCP_AVAILABLE:
    _logger.info("Google Workspace MCP adapter configured")
else:
    _logger.debug("Google Workspace MCP adapter not configured")
