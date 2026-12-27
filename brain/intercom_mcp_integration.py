"""Intercom MCP integration for OKTIMAS.

Intercom MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kaosensei/intercom-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INTERCOM_MCP_URL',)
_INTERCOM_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INTERCOM_MCP_ENDPOINT = _val
        break
_INTERCOM_MCP_AVAILABLE = bool(_INTERCOM_MCP_ENDPOINT)
_INTERCOM_MCP_IMPORT_ERROR = None if _INTERCOM_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Intercom MCP adapter"
)


_logger = logging.getLogger("oktimas.intercom_mcp")


def is_intercom_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INTERCOM_MCP_AVAILABLE


def intercom_mcp_memory_add(text: str, namespace: str = "intercom_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Intercom MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def intercom_mcp_memory_search(query: str, namespace: str = "intercom_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Intercom MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def intercom_mcp_get_info() -> dict:
    """Return Intercom MCP integration info for discovery/registry."""
    return {
        "name": "Intercom MCP",
        "repo": "https://github.com/kaosensei/intercom-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _INTERCOM_MCP_AVAILABLE,
        "load_error": _INTERCOM_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_intercom_mcp_available",
            "intercom_mcp_memory_add",
            "intercom_mcp_memory_search",
        ],
    }


__all__ = [
    "is_intercom_mcp_available",
    "intercom_mcp_memory_add",
    "intercom_mcp_memory_search",
    "intercom_mcp_get_info",
]

if _INTERCOM_MCP_AVAILABLE:
    _logger.info("Intercom MCP adapter configured")
else:
    _logger.debug("Intercom MCP adapter not configured")
