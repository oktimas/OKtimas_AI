"""Joomla Ops MCP integration for OKTIMAS.

Joomla Ops MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/joomla/joomla-operations-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JOOMLA_OPS_MCP_URL',)
_JOOMLA_OPS_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JOOMLA_OPS_MCP_ENDPOINT = _val
        break
_JOOMLA_OPS_MCP_AVAILABLE = bool(_JOOMLA_OPS_MCP_ENDPOINT)
_JOOMLA_OPS_MCP_IMPORT_ERROR = None if _JOOMLA_OPS_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Joomla Ops MCP adapter"
)


_logger = logging.getLogger("oktimas.joomla_ops_mcp")


def is_joomla_ops_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JOOMLA_OPS_MCP_AVAILABLE


def joomla_ops_mcp_memory_add(text: str, namespace: str = "joomla_ops_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Joomla Ops MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def joomla_ops_mcp_memory_search(query: str, namespace: str = "joomla_ops_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Joomla Ops MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def joomla_ops_mcp_get_info() -> dict:
    """Return Joomla Ops MCP integration info for discovery/registry."""
    return {
        "name": "Joomla Ops MCP",
        "repo": "https://github.com/joomla/joomla-operations-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _JOOMLA_OPS_MCP_AVAILABLE,
        "load_error": _JOOMLA_OPS_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_joomla_ops_mcp_available",
            "joomla_ops_mcp_memory_add",
            "joomla_ops_mcp_memory_search",
        ],
    }


__all__ = [
    "is_joomla_ops_mcp_available",
    "joomla_ops_mcp_memory_add",
    "joomla_ops_mcp_memory_search",
    "joomla_ops_mcp_get_info",
]

if _JOOMLA_OPS_MCP_AVAILABLE:
    _logger.info("Joomla Ops MCP adapter configured")
else:
    _logger.debug("Joomla Ops MCP adapter not configured")
