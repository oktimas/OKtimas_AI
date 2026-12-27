"""mcp-google-map integration for OKTIMAS.

mcp-google-map (MIT) [24] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cablate/mcp-google-map

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_GOOGLE_MAP_I_URL',)
_MCP_GOOGLE_MAP_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_GOOGLE_MAP_I_ENDPOINT = _val
        break
_MCP_GOOGLE_MAP_I_AVAILABLE = bool(_MCP_GOOGLE_MAP_I_ENDPOINT)
_MCP_GOOGLE_MAP_I_IMPORT_ERROR = None if _MCP_GOOGLE_MAP_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mcp-google-map adapter"
)


_logger = logging.getLogger("oktimas.mcp_google_map_i")


def is_mcp_google_map_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_GOOGLE_MAP_I_AVAILABLE


def mcp_google_map_i_memory_add(text: str, namespace: str = "mcp_google_map_i") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-google-map namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_google_map_i_memory_search(query: str, namespace: str = "mcp_google_map_i", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-google-map notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_google_map_i_get_info() -> dict:
    """Return mcp-google-map integration info for discovery/registry."""
    return {
        "name": "mcp-google-map",
        "repo": "https://github.com/cablate/mcp-google-map",
        "license": "MIT",
        "kind": "adapter",
        "available": _MCP_GOOGLE_MAP_I_AVAILABLE,
        "load_error": _MCP_GOOGLE_MAP_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_google_map_i_available",
            "mcp_google_map_i_memory_add",
            "mcp_google_map_i_memory_search",
        ],
    }


__all__ = [
    "is_mcp_google_map_i_available",
    "mcp_google_map_i_memory_add",
    "mcp_google_map_i_memory_search",
    "mcp_google_map_i_get_info",
]

if _MCP_GOOGLE_MAP_I_AVAILABLE:
    _logger.info("mcp-google-map adapter configured")
else:
    _logger.debug("mcp-google-map adapter not configured")
