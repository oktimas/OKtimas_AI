"""mcp-toolbox integration for OKTIMAS.

mcp-toolbox (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/googleapis/mcp-toolbox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_TOOLBOX_URL',)
_MCP_TOOLBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_TOOLBOX_ENDPOINT = _val
        break
_MCP_TOOLBOX_AVAILABLE = bool(_MCP_TOOLBOX_ENDPOINT)
_MCP_TOOLBOX_IMPORT_ERROR = None if _MCP_TOOLBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mcp-toolbox adapter"
)


_logger = logging.getLogger("oktimas.mcp_toolbox")


def is_mcp_toolbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_TOOLBOX_AVAILABLE


def mcp_toolbox_memory_add(text: str, namespace: str = "mcp_toolbox") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-toolbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_toolbox_memory_search(query: str, namespace: str = "mcp_toolbox", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-toolbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_toolbox_get_info() -> dict:
    """Return mcp-toolbox integration info for discovery/registry."""
    return {
        "name": "mcp-toolbox",
        "repo": "https://github.com/googleapis/mcp-toolbox",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCP_TOOLBOX_AVAILABLE,
        "load_error": _MCP_TOOLBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_toolbox_available",
            "mcp_toolbox_memory_add",
            "mcp_toolbox_memory_search",
        ],
    }


__all__ = [
    "is_mcp_toolbox_available",
    "mcp_toolbox_memory_add",
    "mcp_toolbox_memory_search",
    "mcp_toolbox_get_info",
]

if _MCP_TOOLBOX_AVAILABLE:
    _logger.info("mcp-toolbox adapter configured")
else:
    _logger.debug("mcp-toolbox adapter not configured")
