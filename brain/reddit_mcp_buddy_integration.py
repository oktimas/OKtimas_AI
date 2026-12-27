"""reddit-mcp-buddy integration for OKTIMAS.

reddit-mcp-buddy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/karanb192/reddit-mcp-buddy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REDDIT_MCP_BUDDY_URL',)
_REDDIT_MCP_BUDDY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REDDIT_MCP_BUDDY_ENDPOINT = _val
        break
_REDDIT_MCP_BUDDY_AVAILABLE = bool(_REDDIT_MCP_BUDDY_ENDPOINT)
_REDDIT_MCP_BUDDY_IMPORT_ERROR = None if _REDDIT_MCP_BUDDY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the reddit-mcp-buddy adapter"
)


_logger = logging.getLogger("oktimas.reddit_mcp_buddy")


def is_reddit_mcp_buddy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REDDIT_MCP_BUDDY_AVAILABLE


def reddit_mcp_buddy_memory_add(text: str, namespace: str = "reddit_mcp_buddy") -> str:
    """Store a note in the OKTIMAS memory layer under the reddit-mcp-buddy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def reddit_mcp_buddy_memory_search(query: str, namespace: str = "reddit_mcp_buddy", k: int = 3) -> list:
    """Search OKTIMAS memory for reddit-mcp-buddy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def reddit_mcp_buddy_get_info() -> dict:
    """Return reddit-mcp-buddy integration info for discovery/registry."""
    return {
        "name": "reddit-mcp-buddy",
        "repo": "https://github.com/karanb192/reddit-mcp-buddy",
        "license": "unverified",
        "kind": "adapter",
        "available": _REDDIT_MCP_BUDDY_AVAILABLE,
        "load_error": _REDDIT_MCP_BUDDY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_reddit_mcp_buddy_available",
            "reddit_mcp_buddy_memory_add",
            "reddit_mcp_buddy_memory_search",
        ],
    }


__all__ = [
    "is_reddit_mcp_buddy_available",
    "reddit_mcp_buddy_memory_add",
    "reddit_mcp_buddy_memory_search",
    "reddit_mcp_buddy_get_info",
]

if _REDDIT_MCP_BUDDY_AVAILABLE:
    _logger.info("reddit-mcp-buddy adapter configured")
else:
    _logger.debug("reddit-mcp-buddy adapter not configured")
