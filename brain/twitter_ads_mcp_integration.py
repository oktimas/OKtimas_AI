"""Twitter Ads MCP integration for OKTIMAS.

Twitter Ads MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/twominutereports/twitter-ads-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TWITTER_ADS_MCP_URL',)
_TWITTER_ADS_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TWITTER_ADS_MCP_ENDPOINT = _val
        break
_TWITTER_ADS_MCP_AVAILABLE = bool(_TWITTER_ADS_MCP_ENDPOINT)
_TWITTER_ADS_MCP_IMPORT_ERROR = None if _TWITTER_ADS_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Twitter Ads MCP adapter"
)


_logger = logging.getLogger("oktimas.twitter_ads_mcp")


def is_twitter_ads_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TWITTER_ADS_MCP_AVAILABLE


def twitter_ads_mcp_memory_add(text: str, namespace: str = "twitter_ads_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Twitter Ads MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def twitter_ads_mcp_memory_search(query: str, namespace: str = "twitter_ads_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Twitter Ads MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def twitter_ads_mcp_get_info() -> dict:
    """Return Twitter Ads MCP integration info for discovery/registry."""
    return {
        "name": "Twitter Ads MCP",
        "repo": "https://github.com/twominutereports/twitter-ads-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _TWITTER_ADS_MCP_AVAILABLE,
        "load_error": _TWITTER_ADS_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_twitter_ads_mcp_available",
            "twitter_ads_mcp_memory_add",
            "twitter_ads_mcp_memory_search",
        ],
    }


__all__ = [
    "is_twitter_ads_mcp_available",
    "twitter_ads_mcp_memory_add",
    "twitter_ads_mcp_memory_search",
    "twitter_ads_mcp_get_info",
]

if _TWITTER_ADS_MCP_AVAILABLE:
    _logger.info("Twitter Ads MCP adapter configured")
else:
    _logger.debug("Twitter Ads MCP adapter not configured")
