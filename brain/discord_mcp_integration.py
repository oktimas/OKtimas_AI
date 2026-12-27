"""Discord MCP integration for OKTIMAS.

Discord MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/saseq/discord-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DISCORD_MCP_URL',)
_DISCORD_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DISCORD_MCP_ENDPOINT = _val
        break
_DISCORD_MCP_AVAILABLE = bool(_DISCORD_MCP_ENDPOINT)
_DISCORD_MCP_IMPORT_ERROR = None if _DISCORD_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Discord MCP adapter"
)


_logger = logging.getLogger("oktimas.discord_mcp")


def is_discord_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DISCORD_MCP_AVAILABLE


def discord_mcp_memory_add(text: str, namespace: str = "discord_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Discord MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def discord_mcp_memory_search(query: str, namespace: str = "discord_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Discord MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def discord_mcp_get_info() -> dict:
    """Return Discord MCP integration info for discovery/registry."""
    return {
        "name": "Discord MCP",
        "repo": "https://github.com/saseq/discord-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _DISCORD_MCP_AVAILABLE,
        "load_error": _DISCORD_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_discord_mcp_available",
            "discord_mcp_memory_add",
            "discord_mcp_memory_search",
        ],
    }


__all__ = [
    "is_discord_mcp_available",
    "discord_mcp_memory_add",
    "discord_mcp_memory_search",
    "discord_mcp_get_info",
]

if _DISCORD_MCP_AVAILABLE:
    _logger.info("Discord MCP adapter configured")
else:
    _logger.debug("Discord MCP adapter not configured")
