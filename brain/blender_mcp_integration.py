"""Blender MCP integration for OKTIMAS.

Blender MCP (MIT) [B140] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ahujasid/blender-mcp

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BLENDER_MCP_URL',)
_BLENDER_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLENDER_MCP_ENDPOINT = _val
        break
_BLENDER_MCP_AVAILABLE = bool(_BLENDER_MCP_ENDPOINT)
_BLENDER_MCP_IMPORT_ERROR = None if _BLENDER_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Blender MCP adapter"
)


_logger = logging.getLogger("oktimas.blender_mcp")


def is_blender_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLENDER_MCP_AVAILABLE


def blender_mcp_memory_add(text: str, namespace: str = "blender_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Blender MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def blender_mcp_memory_search(query: str, namespace: str = "blender_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Blender MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def blender_mcp_get_info() -> dict:
    """Return Blender MCP integration info for discovery/registry."""
    return {
        "name": "Blender MCP",
        "repo": "https://github.com/ahujasid/blender-mcp",
        "license": "MIT",
        "kind": "adapter",
        "available": _BLENDER_MCP_AVAILABLE,
        "load_error": _BLENDER_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_blender_mcp_available",
            "blender_mcp_memory_add",
            "blender_mcp_memory_search",
        ],
    }


__all__ = [
    "is_blender_mcp_available",
    "blender_mcp_memory_add",
    "blender_mcp_memory_search",
    "blender_mcp_get_info",
]

if _BLENDER_MCP_AVAILABLE:
    _logger.info("Blender MCP adapter configured")
else:
    _logger.debug("Blender MCP adapter not configured")
