"""Reddit Ads MCP integration for OKTIMAS.

Reddit Ads MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/filippofinke/reddit-ads-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REDDIT_ADS_MCP_URL',)
_REDDIT_ADS_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REDDIT_ADS_MCP_ENDPOINT = _val
        break
_REDDIT_ADS_MCP_AVAILABLE = bool(_REDDIT_ADS_MCP_ENDPOINT)
_REDDIT_ADS_MCP_IMPORT_ERROR = None if _REDDIT_ADS_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Reddit Ads MCP adapter"
)


_logger = logging.getLogger("oktimas.reddit_ads_mcp")


def is_reddit_ads_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REDDIT_ADS_MCP_AVAILABLE


def reddit_ads_mcp_memory_add(text: str, namespace: str = "reddit_ads_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Reddit Ads MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def reddit_ads_mcp_memory_search(query: str, namespace: str = "reddit_ads_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Reddit Ads MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def reddit_ads_mcp_get_info() -> dict:
    """Return Reddit Ads MCP integration info for discovery/registry."""
    return {
        "name": "Reddit Ads MCP",
        "repo": "https://github.com/filippofinke/reddit-ads-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _REDDIT_ADS_MCP_AVAILABLE,
        "load_error": _REDDIT_ADS_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_reddit_ads_mcp_available",
            "reddit_ads_mcp_memory_add",
            "reddit_ads_mcp_memory_search",
        ],
    }


__all__ = [
    "is_reddit_ads_mcp_available",
    "reddit_ads_mcp_memory_add",
    "reddit_ads_mcp_memory_search",
    "reddit_ads_mcp_get_info",
]

if _REDDIT_ADS_MCP_AVAILABLE:
    _logger.info("Reddit Ads MCP adapter configured")
else:
    _logger.debug("Reddit Ads MCP adapter not configured")
