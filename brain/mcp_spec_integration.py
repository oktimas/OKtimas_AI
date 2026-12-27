"""MCP Specification integration for OKTIMAS.

MCP Specification (MIT) [B126] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelcontextprotocol/modelcontextprotocol

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_SPEC_DIR',)
_MCP_SPEC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_SPEC_ENDPOINT = _val
        break
_MCP_SPEC_AVAILABLE = bool(_MCP_SPEC_ENDPOINT)
_MCP_SPEC_IMPORT_ERROR = None if _MCP_SPEC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MCP Specification adapter"
)


_logger = logging.getLogger("oktimas.mcp_spec")


def is_mcp_spec_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_SPEC_AVAILABLE


def mcp_spec_memory_add(text: str, namespace: str = "mcp_spec") -> str:
    """Store a note in the OKTIMAS memory layer under the MCP Specification namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_spec_memory_search(query: str, namespace: str = "mcp_spec", k: int = 3) -> list:
    """Search OKTIMAS memory for MCP Specification notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_spec_get_info() -> dict:
    """Return MCP Specification integration info for discovery/registry."""
    return {
        "name": "MCP Specification",
        "repo": "https://github.com/modelcontextprotocol/modelcontextprotocol",
        "license": "MIT",
        "kind": "adapter",
        "available": _MCP_SPEC_AVAILABLE,
        "load_error": _MCP_SPEC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_spec_available",
            "mcp_spec_memory_add",
            "mcp_spec_memory_search",
        ],
    }


__all__ = [
    "is_mcp_spec_available",
    "mcp_spec_memory_add",
    "mcp_spec_memory_search",
    "mcp_spec_get_info",
]

if _MCP_SPEC_AVAILABLE:
    _logger.info("MCP Specification adapter configured")
else:
    _logger.debug("MCP Specification adapter not configured")
