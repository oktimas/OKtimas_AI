"""Tivrin MCP integration for OKTIMAS.

Tivrin MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tivrin/tivrin-mcp-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TIVRIN_MCP_URL',)
_TIVRIN_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TIVRIN_MCP_ENDPOINT = _val
        break
_TIVRIN_MCP_AVAILABLE = bool(_TIVRIN_MCP_ENDPOINT)
_TIVRIN_MCP_IMPORT_ERROR = None if _TIVRIN_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Tivrin MCP adapter"
)


_logger = logging.getLogger("oktimas.tivrin_mcp")


def is_tivrin_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TIVRIN_MCP_AVAILABLE


def tivrin_mcp_memory_add(text: str, namespace: str = "tivrin_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Tivrin MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tivrin_mcp_memory_search(query: str, namespace: str = "tivrin_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Tivrin MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tivrin_mcp_get_info() -> dict:
    """Return Tivrin MCP integration info for discovery/registry."""
    return {
        "name": "Tivrin MCP",
        "repo": "https://github.com/tivrin/tivrin-mcp-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _TIVRIN_MCP_AVAILABLE,
        "load_error": _TIVRIN_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tivrin_mcp_available",
            "tivrin_mcp_memory_add",
            "tivrin_mcp_memory_search",
        ],
    }


__all__ = [
    "is_tivrin_mcp_available",
    "tivrin_mcp_memory_add",
    "tivrin_mcp_memory_search",
    "tivrin_mcp_get_info",
]

if _TIVRIN_MCP_AVAILABLE:
    _logger.info("Tivrin MCP adapter configured")
else:
    _logger.debug("Tivrin MCP adapter not configured")
