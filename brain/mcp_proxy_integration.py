"""mcp-proxy integration for OKTIMAS.

mcp-proxy (unverified) [588] — optional Python package bridge with OKTIMAS memory.
https://github.com/sparfenyuk/mcp-proxy

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MCP_PROXY_AVAILABLE = False
_MCP_PROXY_IMPORT_ERROR = None
try:
    import mcp_proxy  # type: ignore
    _MCP_PROXY_AVAILABLE = True
    _MCP_PROXY_IMPORT_ERROR = None
except BaseException as exc:
    _MCP_PROXY_AVAILABLE = False
    _MCP_PROXY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mcp_proxy")
_ENV_REQUIRED = ('MCP_PROXY_URL',)


def is_mcp_proxy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MCP_PROXY_AVAILABLE


def mcp_proxy_memory_add(text: str, namespace: str = "mcp_proxy") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-proxy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_proxy_memory_search(query: str, namespace: str = "mcp_proxy", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-proxy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_proxy_get_info() -> dict:
    """Return mcp-proxy integration info for discovery/registry."""
    info = {
        "name": "mcp-proxy",
        "repo": "https://github.com/sparfenyuk/mcp-proxy",
        "license": "unverified",
        "package": "mcp-proxy",
        "available": _MCP_PROXY_AVAILABLE,
        "load_error": _MCP_PROXY_IMPORT_ERROR,
        "capabilities": [
            "is_mcp_proxy_available",
            "mcp_proxy_memory_add",
            "mcp_proxy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mcp_proxy_available",
    "mcp_proxy_memory_add",
    "mcp_proxy_memory_search",
    "mcp_proxy_get_info",
]

if _MCP_PROXY_AVAILABLE:
    _logger.info("mcp-proxy integration loaded")
else:
    _logger.debug("mcp-proxy not available - no-op bridge")
