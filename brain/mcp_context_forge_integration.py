"""mcp-context-forge integration for OKTIMAS.

mcp-context-forge (unverified) [1500] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/IBM/mcp-context-forge

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MCP_CONTEXT_FORGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_CONTEXT_FORGE_ENDPOINT = _val
        break
_MCP_CONTEXT_FORGE_AVAILABLE = bool(_MCP_CONTEXT_FORGE_ENDPOINT)
_MCP_CONTEXT_FORGE_IMPORT_ERROR = None if _MCP_CONTEXT_FORGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mcp-context-forge adapter"
)


_logger = logging.getLogger("oktimas.mcp_context_forge")


def is_mcp_context_forge_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_CONTEXT_FORGE_AVAILABLE


def mcp_context_forge_memory_add(text: str, namespace: str = "mcp_context_forge") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-context-forge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_context_forge_memory_search(query: str, namespace: str = "mcp_context_forge", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-context-forge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_context_forge_get_info() -> dict:
    """Return mcp-context-forge integration info for discovery/registry."""
    return {
        "name": "mcp-context-forge",
        "repo": "https://github.com/IBM/mcp-context-forge",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCP_CONTEXT_FORGE_AVAILABLE,
        "load_error": _MCP_CONTEXT_FORGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_context_forge_available",
            "mcp_context_forge_memory_add",
            "mcp_context_forge_memory_search",
        ],
    }


__all__ = [
    "is_mcp_context_forge_available",
    "mcp_context_forge_memory_add",
    "mcp_context_forge_memory_search",
    "mcp_context_forge_get_info",
]

if _MCP_CONTEXT_FORGE_AVAILABLE:
    _logger.info("mcp-context-forge adapter configured")
else:
    _logger.debug("mcp-context-forge adapter not configured")
