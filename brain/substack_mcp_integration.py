"""Substack MCP integration for OKTIMAS.

Substack MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/marcomoauro/substack-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUBSTACK_MCP_URL',)
_SUBSTACK_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUBSTACK_MCP_ENDPOINT = _val
        break
_SUBSTACK_MCP_AVAILABLE = bool(_SUBSTACK_MCP_ENDPOINT)
_SUBSTACK_MCP_IMPORT_ERROR = None if _SUBSTACK_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Substack MCP adapter"
)


_logger = logging.getLogger("oktimas.substack_mcp")


def is_substack_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUBSTACK_MCP_AVAILABLE


def substack_mcp_memory_add(text: str, namespace: str = "substack_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Substack MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def substack_mcp_memory_search(query: str, namespace: str = "substack_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Substack MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def substack_mcp_get_info() -> dict:
    """Return Substack MCP integration info for discovery/registry."""
    return {
        "name": "Substack MCP",
        "repo": "https://github.com/marcomoauro/substack-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUBSTACK_MCP_AVAILABLE,
        "load_error": _SUBSTACK_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_substack_mcp_available",
            "substack_mcp_memory_add",
            "substack_mcp_memory_search",
        ],
    }


__all__ = [
    "is_substack_mcp_available",
    "substack_mcp_memory_add",
    "substack_mcp_memory_search",
    "substack_mcp_get_info",
]

if _SUBSTACK_MCP_AVAILABLE:
    _logger.info("Substack MCP adapter configured")
else:
    _logger.debug("Substack MCP adapter not configured")
