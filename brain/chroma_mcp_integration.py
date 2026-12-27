"""Chroma MCP integration for OKTIMAS.

Chroma MCP (Apache Software License) [612] — optional Python package bridge with OKTIMAS memory.
https://github.com/chroma-core/chroma-mcp

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CHROMA_MCP_AVAILABLE = False
_CHROMA_MCP_IMPORT_ERROR = None
try:
    import chroma_mcp  # type: ignore
    _CHROMA_MCP_AVAILABLE = True
    _CHROMA_MCP_IMPORT_ERROR = None
except BaseException as exc:
    _CHROMA_MCP_AVAILABLE = False
    _CHROMA_MCP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.chroma_mcp")
_ENV_REQUIRED = ('CHROMA_MCP_URL',)


def is_chroma_mcp_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CHROMA_MCP_AVAILABLE


def chroma_mcp_memory_add(text: str, namespace: str = "chroma_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Chroma MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chroma_mcp_memory_search(query: str, namespace: str = "chroma_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Chroma MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chroma_mcp_get_info() -> dict:
    """Return Chroma MCP integration info for discovery/registry."""
    info = {
        "name": "Chroma MCP",
        "repo": "https://github.com/chroma-core/chroma-mcp",
        "license": "Apache Software License",
        "package": "chroma-mcp",
        "available": _CHROMA_MCP_AVAILABLE,
        "load_error": _CHROMA_MCP_IMPORT_ERROR,
        "capabilities": [
            "is_chroma_mcp_available",
            "chroma_mcp_memory_add",
            "chroma_mcp_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_chroma_mcp_available",
    "chroma_mcp_memory_add",
    "chroma_mcp_memory_search",
    "chroma_mcp_get_info",
]

if _CHROMA_MCP_AVAILABLE:
    _logger.info("Chroma MCP integration loaded")
else:
    _logger.debug("Chroma MCP not available - no-op bridge")
