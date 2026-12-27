"""mcp-use integration for OKTIMAS.

mcp-use (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mcp-use/mcp-use

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_USE_MCP_USE_URL',)
_MCP_USE_MCP_USE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_USE_MCP_USE_ENDPOINT = _val
        break
_MCP_USE_MCP_USE_AVAILABLE = bool(_MCP_USE_MCP_USE_ENDPOINT)
_MCP_USE_MCP_USE_IMPORT_ERROR = None if _MCP_USE_MCP_USE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mcp-use adapter"
)


_logger = logging.getLogger("oktimas.mcp_use_mcp_use")


def is_mcp_use_mcp_use_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_USE_MCP_USE_AVAILABLE


def mcp_use_mcp_use_memory_add(text: str, namespace: str = "mcp_use_mcp_use") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-use namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_use_mcp_use_memory_search(query: str, namespace: str = "mcp_use_mcp_use", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-use notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_use_mcp_use_get_info() -> dict:
    """Return mcp-use integration info for discovery/registry."""
    return {
        "name": "mcp-use",
        "repo": "https://github.com/mcp-use/mcp-use",
        "license": "MIT",
        "kind": "adapter",
        "available": _MCP_USE_MCP_USE_AVAILABLE,
        "load_error": _MCP_USE_MCP_USE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_use_mcp_use_available",
            "mcp_use_mcp_use_memory_add",
            "mcp_use_mcp_use_memory_search",
        ],
    }


__all__ = [
    "is_mcp_use_mcp_use_available",
    "mcp_use_mcp_use_memory_add",
    "mcp_use_mcp_use_memory_search",
    "mcp_use_mcp_use_get_info",
]

if _MCP_USE_MCP_USE_AVAILABLE:
    _logger.info("mcp-use adapter configured")
else:
    _logger.debug("mcp-use adapter not configured")
