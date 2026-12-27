"""HubSpot MCP integration for OKTIMAS.

HubSpot MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shinzo-labs/hubspot-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HUBSPOT_MCP_URL',)
_HUBSPOT_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUBSPOT_MCP_ENDPOINT = _val
        break
_HUBSPOT_MCP_AVAILABLE = bool(_HUBSPOT_MCP_ENDPOINT)
_HUBSPOT_MCP_IMPORT_ERROR = None if _HUBSPOT_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HubSpot MCP adapter"
)


_logger = logging.getLogger("oktimas.hubspot_mcp")


def is_hubspot_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUBSPOT_MCP_AVAILABLE


def hubspot_mcp_memory_add(text: str, namespace: str = "hubspot_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the HubSpot MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hubspot_mcp_memory_search(query: str, namespace: str = "hubspot_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for HubSpot MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hubspot_mcp_get_info() -> dict:
    """Return HubSpot MCP integration info for discovery/registry."""
    return {
        "name": "HubSpot MCP",
        "repo": "https://github.com/shinzo-labs/hubspot-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _HUBSPOT_MCP_AVAILABLE,
        "load_error": _HUBSPOT_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hubspot_mcp_available",
            "hubspot_mcp_memory_add",
            "hubspot_mcp_memory_search",
        ],
    }


__all__ = [
    "is_hubspot_mcp_available",
    "hubspot_mcp_memory_add",
    "hubspot_mcp_memory_search",
    "hubspot_mcp_get_info",
]

if _HUBSPOT_MCP_AVAILABLE:
    _logger.info("HubSpot MCP adapter configured")
else:
    _logger.debug("HubSpot MCP adapter not configured")
