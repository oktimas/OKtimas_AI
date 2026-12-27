"""Cloudflare MCP integration for OKTIMAS.

Cloudflare MCP (unverified) [605] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cloudflare/mcp-server-cloudflare

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLOUDFLARE_MCP_URL',)
_CLOUDFLARE_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLOUDFLARE_MCP_ENDPOINT = _val
        break
_CLOUDFLARE_MCP_AVAILABLE = bool(_CLOUDFLARE_MCP_ENDPOINT)
_CLOUDFLARE_MCP_IMPORT_ERROR = None if _CLOUDFLARE_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cloudflare MCP adapter"
)


_logger = logging.getLogger("oktimas.cloudflare_mcp")


def is_cloudflare_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLOUDFLARE_MCP_AVAILABLE


def cloudflare_mcp_memory_add(text: str, namespace: str = "cloudflare_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Cloudflare MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cloudflare_mcp_memory_search(query: str, namespace: str = "cloudflare_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Cloudflare MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cloudflare_mcp_get_info() -> dict:
    """Return Cloudflare MCP integration info for discovery/registry."""
    return {
        "name": "Cloudflare MCP",
        "repo": "https://github.com/cloudflare/mcp-server-cloudflare",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLOUDFLARE_MCP_AVAILABLE,
        "load_error": _CLOUDFLARE_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cloudflare_mcp_available",
            "cloudflare_mcp_memory_add",
            "cloudflare_mcp_memory_search",
        ],
    }


__all__ = [
    "is_cloudflare_mcp_available",
    "cloudflare_mcp_memory_add",
    "cloudflare_mcp_memory_search",
    "cloudflare_mcp_get_info",
]

if _CLOUDFLARE_MCP_AVAILABLE:
    _logger.info("Cloudflare MCP adapter configured")
else:
    _logger.debug("Cloudflare MCP adapter not configured")
