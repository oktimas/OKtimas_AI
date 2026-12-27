"""Microsoft MCP Gateway integration for OKTIMAS.

Microsoft MCP Gateway (unverified) [232] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/mcp-gateway

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MICROSOFT_MCP_GATEWAY_URL',)
_MICROSOFT_MCP_GATEWAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MICROSOFT_MCP_GATEWAY_ENDPOINT = _val
        break
_MICROSOFT_MCP_GATEWAY_AVAILABLE = bool(_MICROSOFT_MCP_GATEWAY_ENDPOINT)
_MICROSOFT_MCP_GATEWAY_IMPORT_ERROR = None if _MICROSOFT_MCP_GATEWAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Microsoft MCP Gateway adapter"
)


_logger = logging.getLogger("oktimas.microsoft_mcp_gateway")


def is_microsoft_mcp_gateway_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MICROSOFT_MCP_GATEWAY_AVAILABLE


def microsoft_mcp_gateway_memory_add(text: str, namespace: str = "microsoft_mcp_gateway") -> str:
    """Store a note in the OKTIMAS memory layer under the Microsoft MCP Gateway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def microsoft_mcp_gateway_memory_search(query: str, namespace: str = "microsoft_mcp_gateway", k: int = 3) -> list:
    """Search OKTIMAS memory for Microsoft MCP Gateway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def microsoft_mcp_gateway_get_info() -> dict:
    """Return Microsoft MCP Gateway integration info for discovery/registry."""
    return {
        "name": "Microsoft MCP Gateway",
        "repo": "https://github.com/microsoft/mcp-gateway",
        "license": "unverified",
        "kind": "adapter",
        "available": _MICROSOFT_MCP_GATEWAY_AVAILABLE,
        "load_error": _MICROSOFT_MCP_GATEWAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_microsoft_mcp_gateway_available",
            "microsoft_mcp_gateway_memory_add",
            "microsoft_mcp_gateway_memory_search",
        ],
    }


__all__ = [
    "is_microsoft_mcp_gateway_available",
    "microsoft_mcp_gateway_memory_add",
    "microsoft_mcp_gateway_memory_search",
    "microsoft_mcp_gateway_get_info",
]

if _MICROSOFT_MCP_GATEWAY_AVAILABLE:
    _logger.info("Microsoft MCP Gateway adapter configured")
else:
    _logger.debug("Microsoft MCP Gateway adapter not configured")
