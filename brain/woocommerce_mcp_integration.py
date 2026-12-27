"""WooCommerce MCP integration for OKTIMAS.

WooCommerce MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anthonhassel/woocommerce-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WOOCOMMERCE_MCP_URL',)
_WOOCOMMERCE_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WOOCOMMERCE_MCP_ENDPOINT = _val
        break
_WOOCOMMERCE_MCP_AVAILABLE = bool(_WOOCOMMERCE_MCP_ENDPOINT)
_WOOCOMMERCE_MCP_IMPORT_ERROR = None if _WOOCOMMERCE_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WooCommerce MCP adapter"
)


_logger = logging.getLogger("oktimas.woocommerce_mcp")


def is_woocommerce_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WOOCOMMERCE_MCP_AVAILABLE


def woocommerce_mcp_memory_add(text: str, namespace: str = "woocommerce_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the WooCommerce MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def woocommerce_mcp_memory_search(query: str, namespace: str = "woocommerce_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for WooCommerce MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def woocommerce_mcp_get_info() -> dict:
    """Return WooCommerce MCP integration info for discovery/registry."""
    return {
        "name": "WooCommerce MCP",
        "repo": "https://github.com/anthonhassel/woocommerce-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _WOOCOMMERCE_MCP_AVAILABLE,
        "load_error": _WOOCOMMERCE_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_woocommerce_mcp_available",
            "woocommerce_mcp_memory_add",
            "woocommerce_mcp_memory_search",
        ],
    }


__all__ = [
    "is_woocommerce_mcp_available",
    "woocommerce_mcp_memory_add",
    "woocommerce_mcp_memory_search",
    "woocommerce_mcp_get_info",
]

if _WOOCOMMERCE_MCP_AVAILABLE:
    _logger.info("WooCommerce MCP adapter configured")
else:
    _logger.debug("WooCommerce MCP adapter not configured")
