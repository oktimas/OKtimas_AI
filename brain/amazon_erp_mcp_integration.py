"""Amazon ERP MCP integration for OKTIMAS.

Amazon ERP MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kanggg007/amazon_mcp_erp_integerated_openclaw

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AMAZON_ERP_MCP_URL',)
_AMAZON_ERP_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AMAZON_ERP_MCP_ENDPOINT = _val
        break
_AMAZON_ERP_MCP_AVAILABLE = bool(_AMAZON_ERP_MCP_ENDPOINT)
_AMAZON_ERP_MCP_IMPORT_ERROR = None if _AMAZON_ERP_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Amazon ERP MCP adapter"
)


_logger = logging.getLogger("oktimas.amazon_erp_mcp")


def is_amazon_erp_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AMAZON_ERP_MCP_AVAILABLE


def amazon_erp_mcp_memory_add(text: str, namespace: str = "amazon_erp_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Amazon ERP MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def amazon_erp_mcp_memory_search(query: str, namespace: str = "amazon_erp_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Amazon ERP MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def amazon_erp_mcp_get_info() -> dict:
    """Return Amazon ERP MCP integration info for discovery/registry."""
    return {
        "name": "Amazon ERP MCP",
        "repo": "https://github.com/kanggg007/amazon_mcp_erp_integerated_openclaw",
        "license": "unverified",
        "kind": "adapter",
        "available": _AMAZON_ERP_MCP_AVAILABLE,
        "load_error": _AMAZON_ERP_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_amazon_erp_mcp_available",
            "amazon_erp_mcp_memory_add",
            "amazon_erp_mcp_memory_search",
        ],
    }


__all__ = [
    "is_amazon_erp_mcp_available",
    "amazon_erp_mcp_memory_add",
    "amazon_erp_mcp_memory_search",
    "amazon_erp_mcp_get_info",
]

if _AMAZON_ERP_MCP_AVAILABLE:
    _logger.info("Amazon ERP MCP adapter configured")
else:
    _logger.debug("Amazon ERP MCP adapter not configured")
