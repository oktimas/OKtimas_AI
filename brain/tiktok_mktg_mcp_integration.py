"""TikTok Mktg MCP integration for OKTIMAS.

TikTok Mktg MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thanhtungngo-ux/tiktok-marketing-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TIKTOK_MKTG_MCP_URL',)
_TIKTOK_MKTG_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TIKTOK_MKTG_MCP_ENDPOINT = _val
        break
_TIKTOK_MKTG_MCP_AVAILABLE = bool(_TIKTOK_MKTG_MCP_ENDPOINT)
_TIKTOK_MKTG_MCP_IMPORT_ERROR = None if _TIKTOK_MKTG_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TikTok Mktg MCP adapter"
)


_logger = logging.getLogger("oktimas.tiktok_mktg_mcp")


def is_tiktok_mktg_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TIKTOK_MKTG_MCP_AVAILABLE


def tiktok_mktg_mcp_memory_add(text: str, namespace: str = "tiktok_mktg_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the TikTok Mktg MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tiktok_mktg_mcp_memory_search(query: str, namespace: str = "tiktok_mktg_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for TikTok Mktg MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tiktok_mktg_mcp_get_info() -> dict:
    """Return TikTok Mktg MCP integration info for discovery/registry."""
    return {
        "name": "TikTok Mktg MCP",
        "repo": "https://github.com/thanhtungngo-ux/tiktok-marketing-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _TIKTOK_MKTG_MCP_AVAILABLE,
        "load_error": _TIKTOK_MKTG_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tiktok_mktg_mcp_available",
            "tiktok_mktg_mcp_memory_add",
            "tiktok_mktg_mcp_memory_search",
        ],
    }


__all__ = [
    "is_tiktok_mktg_mcp_available",
    "tiktok_mktg_mcp_memory_add",
    "tiktok_mktg_mcp_memory_search",
    "tiktok_mktg_mcp_get_info",
]

if _TIKTOK_MKTG_MCP_AVAILABLE:
    _logger.info("TikTok Mktg MCP adapter configured")
else:
    _logger.debug("TikTok Mktg MCP adapter not configured")
