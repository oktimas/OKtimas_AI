"""DeusData/codebase-memory-mcp integration for OKTIMAS.

DeusData/codebase-memory-mcp (MIT) [1236] — optional Python package bridge with OKTIMAS memory.
https://github.com/DeusData/codebase-memory-mcp

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CODEBASE_MEMORY_MCP_AVAILABLE = False
_CODEBASE_MEMORY_MCP_IMPORT_ERROR = None
try:
    import codebase_memory_mcp  # type: ignore
    _CODEBASE_MEMORY_MCP_AVAILABLE = True
    _CODEBASE_MEMORY_MCP_IMPORT_ERROR = None
except BaseException as exc:
    _CODEBASE_MEMORY_MCP_AVAILABLE = False
    _CODEBASE_MEMORY_MCP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.codebase_memory_mcp")
_ENV_REQUIRED = ()


def is_codebase_memory_mcp_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CODEBASE_MEMORY_MCP_AVAILABLE


def codebase_memory_mcp_memory_add(text: str, namespace: str = "codebase_memory_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the DeusData/codebase-memory-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codebase_memory_mcp_memory_search(query: str, namespace: str = "codebase_memory_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for DeusData/codebase-memory-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codebase_memory_mcp_get_info() -> dict:
    """Return DeusData/codebase-memory-mcp integration info for discovery/registry."""
    info = {
        "name": "DeusData/codebase-memory-mcp",
        "repo": "https://github.com/DeusData/codebase-memory-mcp",
        "license": "MIT",
        "package": "codebase-memory-mcp",
        "available": _CODEBASE_MEMORY_MCP_AVAILABLE,
        "load_error": _CODEBASE_MEMORY_MCP_IMPORT_ERROR,
        "capabilities": [
            "is_codebase_memory_mcp_available",
            "codebase_memory_mcp_memory_add",
            "codebase_memory_mcp_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_codebase_memory_mcp_available",
    "codebase_memory_mcp_memory_add",
    "codebase_memory_mcp_memory_search",
    "codebase_memory_mcp_get_info",
]

if _CODEBASE_MEMORY_MCP_AVAILABLE:
    _logger.info("DeusData/codebase-memory-mcp integration loaded")
else:
    _logger.debug("DeusData/codebase-memory-mcp not available - no-op bridge")
