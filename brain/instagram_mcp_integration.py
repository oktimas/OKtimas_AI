"""Instagram MCP integration for OKTIMAS.

Instagram MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/adelaidasofia/instagram-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INSTAGRAM_MCP_URL',)
_INSTAGRAM_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INSTAGRAM_MCP_ENDPOINT = _val
        break
_INSTAGRAM_MCP_AVAILABLE = bool(_INSTAGRAM_MCP_ENDPOINT)
_INSTAGRAM_MCP_IMPORT_ERROR = None if _INSTAGRAM_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Instagram MCP adapter"
)


_logger = logging.getLogger("oktimas.instagram_mcp")


def is_instagram_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INSTAGRAM_MCP_AVAILABLE


def instagram_mcp_memory_add(text: str, namespace: str = "instagram_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Instagram MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def instagram_mcp_memory_search(query: str, namespace: str = "instagram_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Instagram MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def instagram_mcp_get_info() -> dict:
    """Return Instagram MCP integration info for discovery/registry."""
    return {
        "name": "Instagram MCP",
        "repo": "https://github.com/adelaidasofia/instagram-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _INSTAGRAM_MCP_AVAILABLE,
        "load_error": _INSTAGRAM_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_instagram_mcp_available",
            "instagram_mcp_memory_add",
            "instagram_mcp_memory_search",
        ],
    }


__all__ = [
    "is_instagram_mcp_available",
    "instagram_mcp_memory_add",
    "instagram_mcp_memory_search",
    "instagram_mcp_get_info",
]

if _INSTAGRAM_MCP_AVAILABLE:
    _logger.info("Instagram MCP adapter configured")
else:
    _logger.debug("Instagram MCP adapter not configured")
