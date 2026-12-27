"""Kubernetes MCP Server integration for OKTIMAS.

Kubernetes MCP Server (unverified) [607] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Flux159/mcp-server-kubernetes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KUBERNETES_MCP_SERVER_URL',)
_KUBERNETES_MCP_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUBERNETES_MCP_SERVER_ENDPOINT = _val
        break
_KUBERNETES_MCP_SERVER_AVAILABLE = bool(_KUBERNETES_MCP_SERVER_ENDPOINT)
_KUBERNETES_MCP_SERVER_IMPORT_ERROR = None if _KUBERNETES_MCP_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kubernetes MCP Server adapter"
)


_logger = logging.getLogger("oktimas.kubernetes_mcp_server")


def is_kubernetes_mcp_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUBERNETES_MCP_SERVER_AVAILABLE


def kubernetes_mcp_server_memory_add(text: str, namespace: str = "kubernetes_mcp_server") -> str:
    """Store a note in the OKTIMAS memory layer under the Kubernetes MCP Server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kubernetes_mcp_server_memory_search(query: str, namespace: str = "kubernetes_mcp_server", k: int = 3) -> list:
    """Search OKTIMAS memory for Kubernetes MCP Server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kubernetes_mcp_server_get_info() -> dict:
    """Return Kubernetes MCP Server integration info for discovery/registry."""
    return {
        "name": "Kubernetes MCP Server",
        "repo": "https://github.com/Flux159/mcp-server-kubernetes",
        "license": "unverified",
        "kind": "adapter",
        "available": _KUBERNETES_MCP_SERVER_AVAILABLE,
        "load_error": _KUBERNETES_MCP_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kubernetes_mcp_server_available",
            "kubernetes_mcp_server_memory_add",
            "kubernetes_mcp_server_memory_search",
        ],
    }


__all__ = [
    "is_kubernetes_mcp_server_available",
    "kubernetes_mcp_server_memory_add",
    "kubernetes_mcp_server_memory_search",
    "kubernetes_mcp_server_get_info",
]

if _KUBERNETES_MCP_SERVER_AVAILABLE:
    _logger.info("Kubernetes MCP Server adapter configured")
else:
    _logger.debug("Kubernetes MCP Server adapter not configured")
