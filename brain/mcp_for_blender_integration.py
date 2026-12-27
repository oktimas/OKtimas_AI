"""mcp-for-blender integration for OKTIMAS.

mcp-for-blender (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ahujasid/mcp-for-blender

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_FOR_BLENDER_URL',)
_MCP_FOR_BLENDER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_FOR_BLENDER_ENDPOINT = _val
        break
_MCP_FOR_BLENDER_AVAILABLE = bool(_MCP_FOR_BLENDER_ENDPOINT)
_MCP_FOR_BLENDER_IMPORT_ERROR = None if _MCP_FOR_BLENDER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mcp-for-blender adapter"
)


_logger = logging.getLogger("oktimas.mcp_for_blender")


def is_mcp_for_blender_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_FOR_BLENDER_AVAILABLE


def mcp_for_blender_memory_add(text: str, namespace: str = "mcp_for_blender") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-for-blender namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_for_blender_memory_search(query: str, namespace: str = "mcp_for_blender", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-for-blender notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_for_blender_get_info() -> dict:
    """Return mcp-for-blender integration info for discovery/registry."""
    return {
        "name": "mcp-for-blender",
        "repo": "https://github.com/ahujasid/mcp-for-blender",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCP_FOR_BLENDER_AVAILABLE,
        "load_error": _MCP_FOR_BLENDER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_for_blender_available",
            "mcp_for_blender_memory_add",
            "mcp_for_blender_memory_search",
        ],
    }


__all__ = [
    "is_mcp_for_blender_available",
    "mcp_for_blender_memory_add",
    "mcp_for_blender_memory_search",
    "mcp_for_blender_get_info",
]

if _MCP_FOR_BLENDER_AVAILABLE:
    _logger.info("mcp-for-blender adapter configured")
else:
    _logger.debug("mcp-for-blender adapter not configured")
