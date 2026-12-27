"""Desktop Commander MCP integration for OKTIMAS.

Desktop Commander MCP (MIT) [B141] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wonderwhy-er/DesktopCommanderMCP

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DESKTOP_COMMANDER_DIR',)
_DESKTOP_COMMANDER_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DESKTOP_COMMANDER_MCP_ENDPOINT = _val
        break
_DESKTOP_COMMANDER_MCP_AVAILABLE = bool(_DESKTOP_COMMANDER_MCP_ENDPOINT)
_DESKTOP_COMMANDER_MCP_IMPORT_ERROR = None if _DESKTOP_COMMANDER_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Desktop Commander MCP adapter"
)


_logger = logging.getLogger("oktimas.desktop_commander_mcp")


def is_desktop_commander_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DESKTOP_COMMANDER_MCP_AVAILABLE


def desktop_commander_mcp_memory_add(text: str, namespace: str = "desktop_commander_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Desktop Commander MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def desktop_commander_mcp_memory_search(query: str, namespace: str = "desktop_commander_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Desktop Commander MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def desktop_commander_mcp_get_info() -> dict:
    """Return Desktop Commander MCP integration info for discovery/registry."""
    return {
        "name": "Desktop Commander MCP",
        "repo": "https://github.com/wonderwhy-er/DesktopCommanderMCP",
        "license": "MIT",
        "kind": "adapter",
        "available": _DESKTOP_COMMANDER_MCP_AVAILABLE,
        "load_error": _DESKTOP_COMMANDER_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_desktop_commander_mcp_available",
            "desktop_commander_mcp_memory_add",
            "desktop_commander_mcp_memory_search",
        ],
    }


__all__ = [
    "is_desktop_commander_mcp_available",
    "desktop_commander_mcp_memory_add",
    "desktop_commander_mcp_memory_search",
    "desktop_commander_mcp_get_info",
]

if _DESKTOP_COMMANDER_MCP_AVAILABLE:
    _logger.info("Desktop Commander MCP adapter configured")
else:
    _logger.debug("Desktop Commander MCP adapter not configured")
