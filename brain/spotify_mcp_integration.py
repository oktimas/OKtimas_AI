"""Spotify MCP integration for OKTIMAS.

Spotify MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/varunneal/spotify-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPOTIFY_MCP_URL',)
_SPOTIFY_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPOTIFY_MCP_ENDPOINT = _val
        break
_SPOTIFY_MCP_AVAILABLE = bool(_SPOTIFY_MCP_ENDPOINT)
_SPOTIFY_MCP_IMPORT_ERROR = None if _SPOTIFY_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Spotify MCP adapter"
)


_logger = logging.getLogger("oktimas.spotify_mcp")


def is_spotify_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPOTIFY_MCP_AVAILABLE


def spotify_mcp_memory_add(text: str, namespace: str = "spotify_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Spotify MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spotify_mcp_memory_search(query: str, namespace: str = "spotify_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Spotify MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spotify_mcp_get_info() -> dict:
    """Return Spotify MCP integration info for discovery/registry."""
    return {
        "name": "Spotify MCP",
        "repo": "https://github.com/varunneal/spotify-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPOTIFY_MCP_AVAILABLE,
        "load_error": _SPOTIFY_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spotify_mcp_available",
            "spotify_mcp_memory_add",
            "spotify_mcp_memory_search",
        ],
    }


__all__ = [
    "is_spotify_mcp_available",
    "spotify_mcp_memory_add",
    "spotify_mcp_memory_search",
    "spotify_mcp_get_info",
]

if _SPOTIFY_MCP_AVAILABLE:
    _logger.info("Spotify MCP adapter configured")
else:
    _logger.debug("Spotify MCP adapter not configured")
