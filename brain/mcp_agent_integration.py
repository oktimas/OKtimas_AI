"""mcp-agent integration for OKTIMAS.

mcp-agent (Apache-2.0) [B133] — optional Python package bridge with OKTIMAS memory.
https://github.com/lastmile-ai/mcp-agent

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MCP_AGENT_AVAILABLE = False
_MCP_AGENT_IMPORT_ERROR = None
try:
    import mcp_agent  # type: ignore
    _MCP_AGENT_AVAILABLE = True
    _MCP_AGENT_IMPORT_ERROR = None
except Exception as exc:
    _MCP_AGENT_AVAILABLE = False
    _MCP_AGENT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mcp_agent")
_ENV_REQUIRED = ()


def is_mcp_agent_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MCP_AGENT_AVAILABLE


def mcp_agent_memory_add(text: str, namespace: str = "mcp_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_agent_memory_search(query: str, namespace: str = "mcp_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_agent_get_info() -> dict:
    """Return mcp-agent integration info for discovery/registry."""
    info = {
        "name": "mcp-agent",
        "repo": "https://github.com/lastmile-ai/mcp-agent",
        "license": "Apache-2.0",
        "package": "mcp-agent",
        "available": _MCP_AGENT_AVAILABLE,
        "load_error": _MCP_AGENT_IMPORT_ERROR,
        "capabilities": [
            "is_mcp_agent_available",
            "mcp_agent_memory_add",
            "mcp_agent_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mcp_agent_available",
    "mcp_agent_memory_add",
    "mcp_agent_memory_search",
    "mcp_agent_get_info",
]

if _MCP_AGENT_AVAILABLE:
    _logger.info("mcp-agent integration loaded")
else:
    _logger.debug("mcp-agent not available - no-op bridge")
