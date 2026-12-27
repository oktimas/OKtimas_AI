"""YouTube MCP integration for OKTIMAS.

YouTube MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ia-programming/youtube-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YOUTUBE_MCP_URL',)
_YOUTUBE_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YOUTUBE_MCP_ENDPOINT = _val
        break
_YOUTUBE_MCP_AVAILABLE = bool(_YOUTUBE_MCP_ENDPOINT)
_YOUTUBE_MCP_IMPORT_ERROR = None if _YOUTUBE_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the YouTube MCP adapter"
)


_logger = logging.getLogger("oktimas.youtube_mcp")


def is_youtube_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YOUTUBE_MCP_AVAILABLE


def youtube_mcp_memory_add(text: str, namespace: str = "youtube_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the YouTube MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def youtube_mcp_memory_search(query: str, namespace: str = "youtube_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for YouTube MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def youtube_mcp_get_info() -> dict:
    """Return YouTube MCP integration info for discovery/registry."""
    return {
        "name": "YouTube MCP",
        "repo": "https://github.com/ia-programming/youtube-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _YOUTUBE_MCP_AVAILABLE,
        "load_error": _YOUTUBE_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_youtube_mcp_available",
            "youtube_mcp_memory_add",
            "youtube_mcp_memory_search",
        ],
    }


__all__ = [
    "is_youtube_mcp_available",
    "youtube_mcp_memory_add",
    "youtube_mcp_memory_search",
    "youtube_mcp_get_info",
]

if _YOUTUBE_MCP_AVAILABLE:
    _logger.info("YouTube MCP adapter configured")
else:
    _logger.debug("YouTube MCP adapter not configured")
