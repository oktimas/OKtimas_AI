"""MCP Java SDK integration for OKTIMAS.

MCP Java SDK (MIT) [B128] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelcontextprotocol/java-sdk

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_JAVA_DIR',)
_MCP_JAVA_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_JAVA_SDK_ENDPOINT = _val
        break
_MCP_JAVA_SDK_AVAILABLE = bool(_MCP_JAVA_SDK_ENDPOINT)
_MCP_JAVA_SDK_IMPORT_ERROR = None if _MCP_JAVA_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MCP Java SDK adapter"
)


_logger = logging.getLogger("oktimas.mcp_java_sdk")


def is_mcp_java_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_JAVA_SDK_AVAILABLE


def mcp_java_sdk_memory_add(text: str, namespace: str = "mcp_java_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the MCP Java SDK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_java_sdk_memory_search(query: str, namespace: str = "mcp_java_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for MCP Java SDK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_java_sdk_get_info() -> dict:
    """Return MCP Java SDK integration info for discovery/registry."""
    return {
        "name": "MCP Java SDK",
        "repo": "https://github.com/modelcontextprotocol/java-sdk",
        "license": "MIT",
        "kind": "adapter",
        "available": _MCP_JAVA_SDK_AVAILABLE,
        "load_error": _MCP_JAVA_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_java_sdk_available",
            "mcp_java_sdk_memory_add",
            "mcp_java_sdk_memory_search",
        ],
    }


__all__ = [
    "is_mcp_java_sdk_available",
    "mcp_java_sdk_memory_add",
    "mcp_java_sdk_memory_search",
    "mcp_java_sdk_get_info",
]

if _MCP_JAVA_SDK_AVAILABLE:
    _logger.info("MCP Java SDK adapter configured")
else:
    _logger.debug("MCP Java SDK adapter not configured")
