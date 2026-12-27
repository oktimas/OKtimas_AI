"""docker-mcp-gateway integration for OKTIMAS.

docker-mcp-gateway (unverified) [1501] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/docker/mcp-gateway

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MCP_GATEWAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_GATEWAY_ENDPOINT = _val
        break
_MCP_GATEWAY_AVAILABLE = bool(_MCP_GATEWAY_ENDPOINT)
_MCP_GATEWAY_IMPORT_ERROR = None if _MCP_GATEWAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the docker-mcp-gateway adapter"
)


_logger = logging.getLogger("oktimas.mcp_gateway")


def is_mcp_gateway_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_GATEWAY_AVAILABLE


def mcp_gateway_memory_add(text: str, namespace: str = "mcp_gateway") -> str:
    """Store a note in the OKTIMAS memory layer under the docker-mcp-gateway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_gateway_memory_search(query: str, namespace: str = "mcp_gateway", k: int = 3) -> list:
    """Search OKTIMAS memory for docker-mcp-gateway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_gateway_get_info() -> dict:
    """Return docker-mcp-gateway integration info for discovery/registry."""
    return {
        "name": "docker-mcp-gateway",
        "repo": "https://github.com/docker/mcp-gateway",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCP_GATEWAY_AVAILABLE,
        "load_error": _MCP_GATEWAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_gateway_available",
            "mcp_gateway_memory_add",
            "mcp_gateway_memory_search",
        ],
    }


__all__ = [
    "is_mcp_gateway_available",
    "mcp_gateway_memory_add",
    "mcp_gateway_memory_search",
    "mcp_gateway_get_info",
]

if _MCP_GATEWAY_AVAILABLE:
    _logger.info("docker-mcp-gateway adapter configured")
else:
    _logger.debug("docker-mcp-gateway adapter not configured")
