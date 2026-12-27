"""mcp-use integration for OKTIMAS.

mcp-use (MIT) [B132] — optional Python package bridge with OKTIMAS memory.
https://github.com/mcp-use/mcp-use

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MCP_USE_AVAILABLE = False
_MCP_USE_IMPORT_ERROR = None
try:
    import mcp_use  # type: ignore
    _MCP_USE_AVAILABLE = True
    _MCP_USE_IMPORT_ERROR = None
except Exception as exc:
    _MCP_USE_AVAILABLE = False
    _MCP_USE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mcp_use")
_ENV_REQUIRED = ()


def is_mcp_use_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MCP_USE_AVAILABLE


def mcp_use_memory_add(text: str, namespace: str = "mcp_use") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-use namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_use_memory_search(query: str, namespace: str = "mcp_use", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-use notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_use_get_info() -> dict:
    """Return mcp-use integration info for discovery/registry."""
    info = {
        "name": "mcp-use",
        "repo": "https://github.com/mcp-use/mcp-use",
        "license": "MIT",
        "package": "mcp-use",
        "available": _MCP_USE_AVAILABLE,
        "load_error": _MCP_USE_IMPORT_ERROR,
        "capabilities": [
            "is_mcp_use_available",
            "mcp_use_memory_add",
            "mcp_use_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mcp_use_available",
    "mcp_use_memory_add",
    "mcp_use_memory_search",
    "mcp_use_get_info",
]

if _MCP_USE_AVAILABLE:
    _logger.info("mcp-use integration loaded")
else:
    _logger.debug("mcp-use not available - no-op bridge")
