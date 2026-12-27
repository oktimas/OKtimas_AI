"""mcp-go integration for OKTIMAS.

mcp-go (MIT) [B131] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mark3labs/mcp-go

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_GO_DIR',)
_MCP_GO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_GO_ENDPOINT = _val
        break
_MCP_GO_AVAILABLE = bool(_MCP_GO_ENDPOINT)
_MCP_GO_IMPORT_ERROR = None if _MCP_GO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mcp-go adapter"
)


_logger = logging.getLogger("oktimas.mcp_go")


def is_mcp_go_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_GO_AVAILABLE


def mcp_go_memory_add(text: str, namespace: str = "mcp_go") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-go namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_go_memory_search(query: str, namespace: str = "mcp_go", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-go notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_go_get_info() -> dict:
    """Return mcp-go integration info for discovery/registry."""
    return {
        "name": "mcp-go",
        "repo": "https://github.com/mark3labs/mcp-go",
        "license": "MIT",
        "kind": "adapter",
        "available": _MCP_GO_AVAILABLE,
        "load_error": _MCP_GO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_go_available",
            "mcp_go_memory_add",
            "mcp_go_memory_search",
        ],
    }


__all__ = [
    "is_mcp_go_available",
    "mcp_go_memory_add",
    "mcp_go_memory_search",
    "mcp_go_get_info",
]

if _MCP_GO_AVAILABLE:
    _logger.info("mcp-go adapter configured")
else:
    _logger.debug("mcp-go adapter not configured")
