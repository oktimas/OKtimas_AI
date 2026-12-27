"""mcp-framework integration for OKTIMAS.

mcp-framework (unverified) [592] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/QuantGeekDev/mcp-framework

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_FRAMEWORK_URL',)
_MCP_FRAMEWORK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_FRAMEWORK_ENDPOINT = _val
        break
_MCP_FRAMEWORK_AVAILABLE = bool(_MCP_FRAMEWORK_ENDPOINT)
_MCP_FRAMEWORK_IMPORT_ERROR = None if _MCP_FRAMEWORK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mcp-framework adapter"
)


_logger = logging.getLogger("oktimas.mcp_framework")


def is_mcp_framework_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_FRAMEWORK_AVAILABLE


def mcp_framework_memory_add(text: str, namespace: str = "mcp_framework") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-framework namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_framework_memory_search(query: str, namespace: str = "mcp_framework", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-framework notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_framework_get_info() -> dict:
    """Return mcp-framework integration info for discovery/registry."""
    return {
        "name": "mcp-framework",
        "repo": "https://github.com/QuantGeekDev/mcp-framework",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCP_FRAMEWORK_AVAILABLE,
        "load_error": _MCP_FRAMEWORK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_framework_available",
            "mcp_framework_memory_add",
            "mcp_framework_memory_search",
        ],
    }


__all__ = [
    "is_mcp_framework_available",
    "mcp_framework_memory_add",
    "mcp_framework_memory_search",
    "mcp_framework_get_info",
]

if _MCP_FRAMEWORK_AVAILABLE:
    _logger.info("mcp-framework adapter configured")
else:
    _logger.debug("mcp-framework adapter not configured")
