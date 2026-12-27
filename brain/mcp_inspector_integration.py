"""MCP Inspector integration for OKTIMAS.

MCP Inspector (MIT) [B125] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelcontextprotocol/inspector

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_INSPECTOR_DIR',)
_MCP_INSPECTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_INSPECTOR_ENDPOINT = _val
        break
_MCP_INSPECTOR_AVAILABLE = bool(_MCP_INSPECTOR_ENDPOINT)
_MCP_INSPECTOR_IMPORT_ERROR = None if _MCP_INSPECTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MCP Inspector adapter"
)


_logger = logging.getLogger("oktimas.mcp_inspector")


def is_mcp_inspector_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_INSPECTOR_AVAILABLE


def mcp_inspector_memory_add(text: str, namespace: str = "mcp_inspector") -> str:
    """Store a note in the OKTIMAS memory layer under the MCP Inspector namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_inspector_memory_search(query: str, namespace: str = "mcp_inspector", k: int = 3) -> list:
    """Search OKTIMAS memory for MCP Inspector notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_inspector_get_info() -> dict:
    """Return MCP Inspector integration info for discovery/registry."""
    return {
        "name": "MCP Inspector",
        "repo": "https://github.com/modelcontextprotocol/inspector",
        "license": "MIT",
        "kind": "adapter",
        "available": _MCP_INSPECTOR_AVAILABLE,
        "load_error": _MCP_INSPECTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_inspector_available",
            "mcp_inspector_memory_add",
            "mcp_inspector_memory_search",
        ],
    }


__all__ = [
    "is_mcp_inspector_available",
    "mcp_inspector_memory_add",
    "mcp_inspector_memory_search",
    "mcp_inspector_get_info",
]

if _MCP_INSPECTOR_AVAILABLE:
    _logger.info("MCP Inspector adapter configured")
else:
    _logger.debug("MCP Inspector adapter not configured")
