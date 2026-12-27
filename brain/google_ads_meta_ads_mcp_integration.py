"""google-ads-meta-ads-mcp integration for OKTIMAS.

google-ads-meta-ads-mcp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/irinabuht12-oss/google-ads-meta-ads-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOOGLE_ADS_META_ADS_MCP_URL',)
_GOOGLE_ADS_META_ADS_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOOGLE_ADS_META_ADS_MCP_ENDPOINT = _val
        break
_GOOGLE_ADS_META_ADS_MCP_AVAILABLE = bool(_GOOGLE_ADS_META_ADS_MCP_ENDPOINT)
_GOOGLE_ADS_META_ADS_MCP_IMPORT_ERROR = None if _GOOGLE_ADS_META_ADS_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the google-ads-meta-ads-mcp adapter"
)


_logger = logging.getLogger("oktimas.google_ads_meta_ads_mcp")


def is_google_ads_meta_ads_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOOGLE_ADS_META_ADS_MCP_AVAILABLE


def google_ads_meta_ads_mcp_memory_add(text: str, namespace: str = "google_ads_meta_ads_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the google-ads-meta-ads-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def google_ads_meta_ads_mcp_memory_search(query: str, namespace: str = "google_ads_meta_ads_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for google-ads-meta-ads-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def google_ads_meta_ads_mcp_get_info() -> dict:
    """Return google-ads-meta-ads-mcp integration info for discovery/registry."""
    return {
        "name": "google-ads-meta-ads-mcp",
        "repo": "https://github.com/irinabuht12-oss/google-ads-meta-ads-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOOGLE_ADS_META_ADS_MCP_AVAILABLE,
        "load_error": _GOOGLE_ADS_META_ADS_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_google_ads_meta_ads_mcp_available",
            "google_ads_meta_ads_mcp_memory_add",
            "google_ads_meta_ads_mcp_memory_search",
        ],
    }


__all__ = [
    "is_google_ads_meta_ads_mcp_available",
    "google_ads_meta_ads_mcp_memory_add",
    "google_ads_meta_ads_mcp_memory_search",
    "google_ads_meta_ads_mcp_get_info",
]

if _GOOGLE_ADS_META_ADS_MCP_AVAILABLE:
    _logger.info("google-ads-meta-ads-mcp adapter configured")
else:
    _logger.debug("google-ads-meta-ads-mcp adapter not configured")
