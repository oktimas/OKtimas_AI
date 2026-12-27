"""Ebay Ads MCP integration for OKTIMAS.

Ebay Ads MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eBay/npm-public-api-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EBAY_ADS_MCP_URL',)
_EBAY_ADS_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EBAY_ADS_MCP_ENDPOINT = _val
        break
_EBAY_ADS_MCP_AVAILABLE = bool(_EBAY_ADS_MCP_ENDPOINT)
_EBAY_ADS_MCP_IMPORT_ERROR = None if _EBAY_ADS_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ebay Ads MCP adapter"
)


_logger = logging.getLogger("oktimas.ebay_ads_mcp")


def is_ebay_ads_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EBAY_ADS_MCP_AVAILABLE


def ebay_ads_mcp_memory_add(text: str, namespace: str = "ebay_ads_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Ebay Ads MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ebay_ads_mcp_memory_search(query: str, namespace: str = "ebay_ads_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Ebay Ads MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ebay_ads_mcp_get_info() -> dict:
    """Return Ebay Ads MCP integration info for discovery/registry."""
    return {
        "name": "Ebay Ads MCP",
        "repo": "https://github.com/eBay/npm-public-api-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _EBAY_ADS_MCP_AVAILABLE,
        "load_error": _EBAY_ADS_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ebay_ads_mcp_available",
            "ebay_ads_mcp_memory_add",
            "ebay_ads_mcp_memory_search",
        ],
    }


__all__ = [
    "is_ebay_ads_mcp_available",
    "ebay_ads_mcp_memory_add",
    "ebay_ads_mcp_memory_search",
    "ebay_ads_mcp_get_info",
]

if _EBAY_ADS_MCP_AVAILABLE:
    _logger.info("Ebay Ads MCP adapter configured")
else:
    _logger.debug("Ebay Ads MCP adapter not configured")
