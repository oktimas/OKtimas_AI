"""MCP C# SDK integration for OKTIMAS.

MCP C# SDK (MIT) [B130] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelcontextprotocol/csharp-sdk

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_CSHARP_DIR',)
_MCP_CSHARP_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_CSHARP_SDK_ENDPOINT = _val
        break
_MCP_CSHARP_SDK_AVAILABLE = bool(_MCP_CSHARP_SDK_ENDPOINT)
_MCP_CSHARP_SDK_IMPORT_ERROR = None if _MCP_CSHARP_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MCP C# SDK adapter"
)


_logger = logging.getLogger("oktimas.mcp_csharp_sdk")


def is_mcp_csharp_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_CSHARP_SDK_AVAILABLE


def mcp_csharp_sdk_memory_add(text: str, namespace: str = "mcp_csharp_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the MCP C# SDK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_csharp_sdk_memory_search(query: str, namespace: str = "mcp_csharp_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for MCP C# SDK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_csharp_sdk_get_info() -> dict:
    """Return MCP C# SDK integration info for discovery/registry."""
    return {
        "name": "MCP C# SDK",
        "repo": "https://github.com/modelcontextprotocol/csharp-sdk",
        "license": "MIT",
        "kind": "adapter",
        "available": _MCP_CSHARP_SDK_AVAILABLE,
        "load_error": _MCP_CSHARP_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_csharp_sdk_available",
            "mcp_csharp_sdk_memory_add",
            "mcp_csharp_sdk_memory_search",
        ],
    }


__all__ = [
    "is_mcp_csharp_sdk_available",
    "mcp_csharp_sdk_memory_add",
    "mcp_csharp_sdk_memory_search",
    "mcp_csharp_sdk_get_info",
]

if _MCP_CSHARP_SDK_AVAILABLE:
    _logger.info("MCP C# SDK adapter configured")
else:
    _logger.debug("MCP C# SDK adapter not configured")
