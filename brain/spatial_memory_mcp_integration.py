"""spatial-memory-mcp integration for OKTIMAS.

spatial-memory-mcp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/arman-tech/spatial-memory-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPATIAL_MEMORY_MCP_URL',)
_SPATIAL_MEMORY_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPATIAL_MEMORY_MCP_ENDPOINT = _val
        break
_SPATIAL_MEMORY_MCP_AVAILABLE = bool(_SPATIAL_MEMORY_MCP_ENDPOINT)
_SPATIAL_MEMORY_MCP_IMPORT_ERROR = None if _SPATIAL_MEMORY_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the spatial-memory-mcp adapter"
)


_logger = logging.getLogger("oktimas.spatial_memory_mcp")


def is_spatial_memory_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPATIAL_MEMORY_MCP_AVAILABLE


def spatial_memory_mcp_memory_add(text: str, namespace: str = "spatial_memory_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the spatial-memory-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spatial_memory_mcp_memory_search(query: str, namespace: str = "spatial_memory_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for spatial-memory-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spatial_memory_mcp_get_info() -> dict:
    """Return spatial-memory-mcp integration info for discovery/registry."""
    return {
        "name": "spatial-memory-mcp",
        "repo": "https://github.com/arman-tech/spatial-memory-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPATIAL_MEMORY_MCP_AVAILABLE,
        "load_error": _SPATIAL_MEMORY_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spatial_memory_mcp_available",
            "spatial_memory_mcp_memory_add",
            "spatial_memory_mcp_memory_search",
        ],
    }


__all__ = [
    "is_spatial_memory_mcp_available",
    "spatial_memory_mcp_memory_add",
    "spatial_memory_mcp_memory_search",
    "spatial_memory_mcp_get_info",
]

if _SPATIAL_MEMORY_MCP_AVAILABLE:
    _logger.info("spatial-memory-mcp adapter configured")
else:
    _logger.debug("spatial-memory-mcp adapter not configured")
