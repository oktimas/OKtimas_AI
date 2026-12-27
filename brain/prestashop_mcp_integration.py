"""Prestashop MCP integration for OKTIMAS.

Prestashop MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/florinel-chis/prestashop-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PRESTASHOP_MCP_URL',)
_PRESTASHOP_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PRESTASHOP_MCP_ENDPOINT = _val
        break
_PRESTASHOP_MCP_AVAILABLE = bool(_PRESTASHOP_MCP_ENDPOINT)
_PRESTASHOP_MCP_IMPORT_ERROR = None if _PRESTASHOP_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Prestashop MCP adapter"
)


_logger = logging.getLogger("oktimas.prestashop_mcp")


def is_prestashop_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PRESTASHOP_MCP_AVAILABLE


def prestashop_mcp_memory_add(text: str, namespace: str = "prestashop_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Prestashop MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prestashop_mcp_memory_search(query: str, namespace: str = "prestashop_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Prestashop MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def prestashop_mcp_get_info() -> dict:
    """Return Prestashop MCP integration info for discovery/registry."""
    return {
        "name": "Prestashop MCP",
        "repo": "https://github.com/florinel-chis/prestashop-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _PRESTASHOP_MCP_AVAILABLE,
        "load_error": _PRESTASHOP_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_prestashop_mcp_available",
            "prestashop_mcp_memory_add",
            "prestashop_mcp_memory_search",
        ],
    }


__all__ = [
    "is_prestashop_mcp_available",
    "prestashop_mcp_memory_add",
    "prestashop_mcp_memory_search",
    "prestashop_mcp_get_info",
]

if _PRESTASHOP_MCP_AVAILABLE:
    _logger.info("Prestashop MCP adapter configured")
else:
    _logger.debug("Prestashop MCP adapter not configured")
