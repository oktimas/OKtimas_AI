"""Facebook MCP integration for OKTIMAS.

Facebook MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hasdata/facebook-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FACEBOOK_MCP_URL',)
_FACEBOOK_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FACEBOOK_MCP_ENDPOINT = _val
        break
_FACEBOOK_MCP_AVAILABLE = bool(_FACEBOOK_MCP_ENDPOINT)
_FACEBOOK_MCP_IMPORT_ERROR = None if _FACEBOOK_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Facebook MCP adapter"
)


_logger = logging.getLogger("oktimas.facebook_mcp")


def is_facebook_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FACEBOOK_MCP_AVAILABLE


def facebook_mcp_memory_add(text: str, namespace: str = "facebook_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Facebook MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def facebook_mcp_memory_search(query: str, namespace: str = "facebook_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Facebook MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def facebook_mcp_get_info() -> dict:
    """Return Facebook MCP integration info for discovery/registry."""
    return {
        "name": "Facebook MCP",
        "repo": "https://github.com/hasdata/facebook-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _FACEBOOK_MCP_AVAILABLE,
        "load_error": _FACEBOOK_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_facebook_mcp_available",
            "facebook_mcp_memory_add",
            "facebook_mcp_memory_search",
        ],
    }


__all__ = [
    "is_facebook_mcp_available",
    "facebook_mcp_memory_add",
    "facebook_mcp_memory_search",
    "facebook_mcp_get_info",
]

if _FACEBOOK_MCP_AVAILABLE:
    _logger.info("Facebook MCP adapter configured")
else:
    _logger.debug("Facebook MCP adapter not configured")
