"""FastAPI-MCP integration for OKTIMAS.

FastAPI-MCP (MIT License) [593] — optional Python package bridge with OKTIMAS memory.
https://github.com/tadata-org/fastapi_mcp

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FASTAPI_MCP_AVAILABLE = False
_FASTAPI_MCP_IMPORT_ERROR = None
try:
    import fastapi_mcp  # type: ignore
    _FASTAPI_MCP_AVAILABLE = True
    _FASTAPI_MCP_IMPORT_ERROR = None
except BaseException as exc:
    _FASTAPI_MCP_AVAILABLE = False
    _FASTAPI_MCP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.fastapi_mcp")
_ENV_REQUIRED = ('FASTAPI_MCP_URL',)


def is_fastapi_mcp_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FASTAPI_MCP_AVAILABLE


def fastapi_mcp_memory_add(text: str, namespace: str = "fastapi_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the FastAPI-MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fastapi_mcp_memory_search(query: str, namespace: str = "fastapi_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for FastAPI-MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fastapi_mcp_get_info() -> dict:
    """Return FastAPI-MCP integration info for discovery/registry."""
    info = {
        "name": "FastAPI-MCP",
        "repo": "https://github.com/tadata-org/fastapi_mcp",
        "license": "MIT License",
        "package": "fastapi-mcp",
        "available": _FASTAPI_MCP_AVAILABLE,
        "load_error": _FASTAPI_MCP_IMPORT_ERROR,
        "capabilities": [
            "is_fastapi_mcp_available",
            "fastapi_mcp_memory_add",
            "fastapi_mcp_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_fastapi_mcp_available",
    "fastapi_mcp_memory_add",
    "fastapi_mcp_memory_search",
    "fastapi_mcp_get_info",
]

if _FASTAPI_MCP_AVAILABLE:
    _logger.info("FastAPI-MCP integration loaded")
else:
    _logger.debug("FastAPI-MCP not available - no-op bridge")
