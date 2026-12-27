"""MCP Registry integration for OKTIMAS.

MCP Registry (MIT) [B127] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelcontextprotocol/registry

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_REGISTRY_URL',)
_MCP_REGISTRY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_REGISTRY_ENDPOINT = _val
        break
_MCP_REGISTRY_AVAILABLE = bool(_MCP_REGISTRY_ENDPOINT)
_MCP_REGISTRY_IMPORT_ERROR = None if _MCP_REGISTRY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MCP Registry adapter"
)


_logger = logging.getLogger("oktimas.mcp_registry")


def is_mcp_registry_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_REGISTRY_AVAILABLE


def mcp_registry_memory_add(text: str, namespace: str = "mcp_registry") -> str:
    """Store a note in the OKTIMAS memory layer under the MCP Registry namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_registry_memory_search(query: str, namespace: str = "mcp_registry", k: int = 3) -> list:
    """Search OKTIMAS memory for MCP Registry notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_registry_get_info() -> dict:
    """Return MCP Registry integration info for discovery/registry."""
    return {
        "name": "MCP Registry",
        "repo": "https://github.com/modelcontextprotocol/registry",
        "license": "MIT",
        "kind": "adapter",
        "available": _MCP_REGISTRY_AVAILABLE,
        "load_error": _MCP_REGISTRY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_registry_available",
            "mcp_registry_memory_add",
            "mcp_registry_memory_search",
        ],
    }


__all__ = [
    "is_mcp_registry_available",
    "mcp_registry_memory_add",
    "mcp_registry_memory_search",
    "mcp_registry_get_info",
]

if _MCP_REGISTRY_AVAILABLE:
    _logger.info("MCP Registry adapter configured")
else:
    _logger.debug("MCP Registry adapter not configured")
