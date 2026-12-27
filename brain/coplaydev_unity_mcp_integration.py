"""unity-mcp integration for OKTIMAS.

unity-mcp (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coplaydev/unity-mcp

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COPLAYDEV_UNITY_MCP_URL',)
_COPLAYDEV_UNITY_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COPLAYDEV_UNITY_MCP_ENDPOINT = _val
        break
_COPLAYDEV_UNITY_MCP_AVAILABLE = bool(_COPLAYDEV_UNITY_MCP_ENDPOINT)
_COPLAYDEV_UNITY_MCP_IMPORT_ERROR = None if _COPLAYDEV_UNITY_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the unity-mcp adapter"
)


_logger = logging.getLogger("oktimas.coplaydev_unity_mcp")


def is_coplaydev_unity_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COPLAYDEV_UNITY_MCP_AVAILABLE


def coplaydev_unity_mcp_memory_add(text: str, namespace: str = "coplaydev_unity_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the unity-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def coplaydev_unity_mcp_memory_search(query: str, namespace: str = "coplaydev_unity_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for unity-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def coplaydev_unity_mcp_get_info() -> dict:
    """Return unity-mcp integration info for discovery/registry."""
    return {
        "name": "unity-mcp",
        "repo": "https://github.com/coplaydev/unity-mcp",
        "license": "MIT",
        "kind": "adapter",
        "available": _COPLAYDEV_UNITY_MCP_AVAILABLE,
        "load_error": _COPLAYDEV_UNITY_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_coplaydev_unity_mcp_available",
            "coplaydev_unity_mcp_memory_add",
            "coplaydev_unity_mcp_memory_search",
        ],
    }


__all__ = [
    "is_coplaydev_unity_mcp_available",
    "coplaydev_unity_mcp_memory_add",
    "coplaydev_unity_mcp_memory_search",
    "coplaydev_unity_mcp_get_info",
]

if _COPLAYDEV_UNITY_MCP_AVAILABLE:
    _logger.info("unity-mcp adapter configured")
else:
    _logger.debug("unity-mcp adapter not configured")
