"""ahujasid/blender-mcp integration for OKTIMAS.

ahujasid/blender-mcp (unverified) [1311] — optional Python package bridge with OKTIMAS memory.
https://github.com/ahujasid/mcp-for-blender

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BLENDER_MCP_2_AVAILABLE = False
_BLENDER_MCP_2_IMPORT_ERROR = None
try:
    import blender_mcp  # type: ignore
    _BLENDER_MCP_2_AVAILABLE = True
    _BLENDER_MCP_2_IMPORT_ERROR = None
except BaseException as exc:
    _BLENDER_MCP_2_AVAILABLE = False
    _BLENDER_MCP_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.blender_mcp_2")
_ENV_REQUIRED = ()


def is_blender_mcp_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BLENDER_MCP_2_AVAILABLE


def blender_mcp_2_memory_add(text: str, namespace: str = "blender_mcp_2") -> str:
    """Store a note in the OKTIMAS memory layer under the ahujasid/blender-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def blender_mcp_2_memory_search(query: str, namespace: str = "blender_mcp_2", k: int = 3) -> list:
    """Search OKTIMAS memory for ahujasid/blender-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def blender_mcp_2_get_info() -> dict:
    """Return ahujasid/blender-mcp integration info for discovery/registry."""
    info = {
        "name": "ahujasid/blender-mcp",
        "repo": "https://github.com/ahujasid/mcp-for-blender",
        "license": "unverified",
        "package": "blender-mcp",
        "available": _BLENDER_MCP_2_AVAILABLE,
        "load_error": _BLENDER_MCP_2_IMPORT_ERROR,
        "capabilities": [
            "is_blender_mcp_2_available",
            "blender_mcp_2_memory_add",
            "blender_mcp_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_blender_mcp_2_available",
    "blender_mcp_2_memory_add",
    "blender_mcp_2_memory_search",
    "blender_mcp_2_get_info",
]

if _BLENDER_MCP_2_AVAILABLE:
    _logger.info("ahujasid/blender-mcp integration loaded")
else:
    _logger.debug("ahujasid/blender-mcp not available - no-op bridge")
