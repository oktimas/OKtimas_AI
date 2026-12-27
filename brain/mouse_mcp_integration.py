"""mouse-mcp integration for OKTIMAS.

mouse-mcp (MIT) [146] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SonicloudTech/mouse-mcp

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOUSE_MCP_URL',)
_MOUSE_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOUSE_MCP_ENDPOINT = _val
        break
_MOUSE_MCP_AVAILABLE = bool(_MOUSE_MCP_ENDPOINT)
_MOUSE_MCP_IMPORT_ERROR = None if _MOUSE_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mouse-mcp adapter"
)


_logger = logging.getLogger("oktimas.mouse_mcp")


def is_mouse_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOUSE_MCP_AVAILABLE


def mouse_mcp_memory_add(text: str, namespace: str = "mouse_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the mouse-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mouse_mcp_memory_search(query: str, namespace: str = "mouse_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for mouse-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mouse_mcp_get_info() -> dict:
    """Return mouse-mcp integration info for discovery/registry."""
    return {
        "name": "mouse-mcp",
        "repo": "https://github.com/SonicloudTech/mouse-mcp",
        "license": "MIT",
        "kind": "adapter",
        "available": _MOUSE_MCP_AVAILABLE,
        "load_error": _MOUSE_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mouse_mcp_available",
            "mouse_mcp_memory_add",
            "mouse_mcp_memory_search",
        ],
    }


__all__ = [
    "is_mouse_mcp_available",
    "mouse_mcp_memory_add",
    "mouse_mcp_memory_search",
    "mouse_mcp_get_info",
]

if _MOUSE_MCP_AVAILABLE:
    _logger.info("mouse-mcp adapter configured")
else:
    _logger.debug("mouse-mcp adapter not configured")
