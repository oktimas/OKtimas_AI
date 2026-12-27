"""BigCommerce MCP integration for OKTIMAS.

BigCommerce MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ackm04/bigcommerce-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BIGCOMMERCE_MCP_URL',)
_BIGCOMMERCE_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIGCOMMERCE_MCP_ENDPOINT = _val
        break
_BIGCOMMERCE_MCP_AVAILABLE = bool(_BIGCOMMERCE_MCP_ENDPOINT)
_BIGCOMMERCE_MCP_IMPORT_ERROR = None if _BIGCOMMERCE_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BigCommerce MCP adapter"
)


_logger = logging.getLogger("oktimas.bigcommerce_mcp")


def is_bigcommerce_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIGCOMMERCE_MCP_AVAILABLE


def bigcommerce_mcp_memory_add(text: str, namespace: str = "bigcommerce_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the BigCommerce MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bigcommerce_mcp_memory_search(query: str, namespace: str = "bigcommerce_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for BigCommerce MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bigcommerce_mcp_get_info() -> dict:
    """Return BigCommerce MCP integration info for discovery/registry."""
    return {
        "name": "BigCommerce MCP",
        "repo": "https://github.com/ackm04/bigcommerce-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIGCOMMERCE_MCP_AVAILABLE,
        "load_error": _BIGCOMMERCE_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bigcommerce_mcp_available",
            "bigcommerce_mcp_memory_add",
            "bigcommerce_mcp_memory_search",
        ],
    }


__all__ = [
    "is_bigcommerce_mcp_available",
    "bigcommerce_mcp_memory_add",
    "bigcommerce_mcp_memory_search",
    "bigcommerce_mcp_get_info",
]

if _BIGCOMMERCE_MCP_AVAILABLE:
    _logger.info("BigCommerce MCP adapter configured")
else:
    _logger.debug("BigCommerce MCP adapter not configured")
