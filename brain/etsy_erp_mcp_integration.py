"""Etsy ERP MCP integration for OKTIMAS.

Etsy ERP MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/etsy/Etsy-Engineering-Career-Ladder

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ETSY_ERP_MCP_URL',)
_ETSY_ERP_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ETSY_ERP_MCP_ENDPOINT = _val
        break
_ETSY_ERP_MCP_AVAILABLE = bool(_ETSY_ERP_MCP_ENDPOINT)
_ETSY_ERP_MCP_IMPORT_ERROR = None if _ETSY_ERP_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Etsy ERP MCP adapter"
)


_logger = logging.getLogger("oktimas.etsy_erp_mcp")


def is_etsy_erp_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ETSY_ERP_MCP_AVAILABLE


def etsy_erp_mcp_memory_add(text: str, namespace: str = "etsy_erp_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Etsy ERP MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def etsy_erp_mcp_memory_search(query: str, namespace: str = "etsy_erp_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Etsy ERP MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def etsy_erp_mcp_get_info() -> dict:
    """Return Etsy ERP MCP integration info for discovery/registry."""
    return {
        "name": "Etsy ERP MCP",
        "repo": "https://github.com/etsy/Etsy-Engineering-Career-Ladder",
        "license": "unverified",
        "kind": "adapter",
        "available": _ETSY_ERP_MCP_AVAILABLE,
        "load_error": _ETSY_ERP_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_etsy_erp_mcp_available",
            "etsy_erp_mcp_memory_add",
            "etsy_erp_mcp_memory_search",
        ],
    }


__all__ = [
    "is_etsy_erp_mcp_available",
    "etsy_erp_mcp_memory_add",
    "etsy_erp_mcp_memory_search",
    "etsy_erp_mcp_get_info",
]

if _ETSY_ERP_MCP_AVAILABLE:
    _logger.info("Etsy ERP MCP adapter configured")
else:
    _logger.debug("Etsy ERP MCP adapter not configured")
