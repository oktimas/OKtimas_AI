"""Asana MCP integration for OKTIMAS.

Asana MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rungtruong/asana-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ASANA_MCP_URL',)
_ASANA_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ASANA_MCP_ENDPOINT = _val
        break
_ASANA_MCP_AVAILABLE = bool(_ASANA_MCP_ENDPOINT)
_ASANA_MCP_IMPORT_ERROR = None if _ASANA_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Asana MCP adapter"
)


_logger = logging.getLogger("oktimas.asana_mcp")


def is_asana_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ASANA_MCP_AVAILABLE


def asana_mcp_memory_add(text: str, namespace: str = "asana_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Asana MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def asana_mcp_memory_search(query: str, namespace: str = "asana_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Asana MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def asana_mcp_get_info() -> dict:
    """Return Asana MCP integration info for discovery/registry."""
    return {
        "name": "Asana MCP",
        "repo": "https://github.com/rungtruong/asana-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _ASANA_MCP_AVAILABLE,
        "load_error": _ASANA_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_asana_mcp_available",
            "asana_mcp_memory_add",
            "asana_mcp_memory_search",
        ],
    }


__all__ = [
    "is_asana_mcp_available",
    "asana_mcp_memory_add",
    "asana_mcp_memory_search",
    "asana_mcp_get_info",
]

if _ASANA_MCP_AVAILABLE:
    _logger.info("Asana MCP adapter configured")
else:
    _logger.debug("Asana MCP adapter not configured")
