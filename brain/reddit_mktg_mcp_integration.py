"""Reddit Mktg MCP integration for OKTIMAS.

Reddit Mktg MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/1036007003-wq/reddit-marketing-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REDDIT_MKTG_MCP_URL',)
_REDDIT_MKTG_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REDDIT_MKTG_MCP_ENDPOINT = _val
        break
_REDDIT_MKTG_MCP_AVAILABLE = bool(_REDDIT_MKTG_MCP_ENDPOINT)
_REDDIT_MKTG_MCP_IMPORT_ERROR = None if _REDDIT_MKTG_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Reddit Mktg MCP adapter"
)


_logger = logging.getLogger("oktimas.reddit_mktg_mcp")


def is_reddit_mktg_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REDDIT_MKTG_MCP_AVAILABLE


def reddit_mktg_mcp_memory_add(text: str, namespace: str = "reddit_mktg_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Reddit Mktg MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def reddit_mktg_mcp_memory_search(query: str, namespace: str = "reddit_mktg_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Reddit Mktg MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def reddit_mktg_mcp_get_info() -> dict:
    """Return Reddit Mktg MCP integration info for discovery/registry."""
    return {
        "name": "Reddit Mktg MCP",
        "repo": "https://github.com/1036007003-wq/reddit-marketing-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _REDDIT_MKTG_MCP_AVAILABLE,
        "load_error": _REDDIT_MKTG_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_reddit_mktg_mcp_available",
            "reddit_mktg_mcp_memory_add",
            "reddit_mktg_mcp_memory_search",
        ],
    }


__all__ = [
    "is_reddit_mktg_mcp_available",
    "reddit_mktg_mcp_memory_add",
    "reddit_mktg_mcp_memory_search",
    "reddit_mktg_mcp_get_info",
]

if _REDDIT_MKTG_MCP_AVAILABLE:
    _logger.info("Reddit Mktg MCP adapter configured")
else:
    _logger.debug("Reddit Mktg MCP adapter not configured")
