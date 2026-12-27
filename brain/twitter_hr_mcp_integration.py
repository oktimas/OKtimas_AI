"""Twitter HR MCP integration for OKTIMAS.

Twitter HR MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/twitter/twitter-text

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TWITTER_HR_MCP_URL',)
_TWITTER_HR_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TWITTER_HR_MCP_ENDPOINT = _val
        break
_TWITTER_HR_MCP_AVAILABLE = bool(_TWITTER_HR_MCP_ENDPOINT)
_TWITTER_HR_MCP_IMPORT_ERROR = None if _TWITTER_HR_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Twitter HR MCP adapter"
)


_logger = logging.getLogger("oktimas.twitter_hr_mcp")


def is_twitter_hr_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TWITTER_HR_MCP_AVAILABLE


def twitter_hr_mcp_memory_add(text: str, namespace: str = "twitter_hr_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Twitter HR MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def twitter_hr_mcp_memory_search(query: str, namespace: str = "twitter_hr_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Twitter HR MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def twitter_hr_mcp_get_info() -> dict:
    """Return Twitter HR MCP integration info for discovery/registry."""
    return {
        "name": "Twitter HR MCP",
        "repo": "https://github.com/twitter/twitter-text",
        "license": "unverified",
        "kind": "adapter",
        "available": _TWITTER_HR_MCP_AVAILABLE,
        "load_error": _TWITTER_HR_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_twitter_hr_mcp_available",
            "twitter_hr_mcp_memory_add",
            "twitter_hr_mcp_memory_search",
        ],
    }


__all__ = [
    "is_twitter_hr_mcp_available",
    "twitter_hr_mcp_memory_add",
    "twitter_hr_mcp_memory_search",
    "twitter_hr_mcp_get_info",
]

if _TWITTER_HR_MCP_AVAILABLE:
    _logger.info("Twitter HR MCP adapter configured")
else:
    _logger.debug("Twitter HR MCP adapter not configured")
