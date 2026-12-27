"""sigbit/mcp-auth-proxy integration for OKTIMAS.

sigbit/mcp-auth-proxy (unverified) [1135] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sigbit/mcp-auth-proxy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MCP_AUTH_PROXY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_AUTH_PROXY_ENDPOINT = _val
        break
_MCP_AUTH_PROXY_AVAILABLE = bool(_MCP_AUTH_PROXY_ENDPOINT)
_MCP_AUTH_PROXY_IMPORT_ERROR = None if _MCP_AUTH_PROXY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sigbit/mcp-auth-proxy adapter"
)


_logger = logging.getLogger("oktimas.mcp_auth_proxy")


def is_mcp_auth_proxy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_AUTH_PROXY_AVAILABLE


def mcp_auth_proxy_memory_add(text: str, namespace: str = "mcp_auth_proxy") -> str:
    """Store a note in the OKTIMAS memory layer under the sigbit/mcp-auth-proxy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_auth_proxy_memory_search(query: str, namespace: str = "mcp_auth_proxy", k: int = 3) -> list:
    """Search OKTIMAS memory for sigbit/mcp-auth-proxy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_auth_proxy_get_info() -> dict:
    """Return sigbit/mcp-auth-proxy integration info for discovery/registry."""
    return {
        "name": "sigbit/mcp-auth-proxy",
        "repo": "https://github.com/sigbit/mcp-auth-proxy",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCP_AUTH_PROXY_AVAILABLE,
        "load_error": _MCP_AUTH_PROXY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_auth_proxy_available",
            "mcp_auth_proxy_memory_add",
            "mcp_auth_proxy_memory_search",
        ],
    }


__all__ = [
    "is_mcp_auth_proxy_available",
    "mcp_auth_proxy_memory_add",
    "mcp_auth_proxy_memory_search",
    "mcp_auth_proxy_get_info",
]

if _MCP_AUTH_PROXY_AVAILABLE:
    _logger.info("sigbit/mcp-auth-proxy adapter configured")
else:
    _logger.debug("sigbit/mcp-auth-proxy adapter not configured")
