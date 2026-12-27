"""mcp-agent integration for OKTIMAS.

mcp-agent (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lastmile-ai/mcp-agent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LASTMILE_AI_MCP_AGENT_URL',)
_LASTMILE_AI_MCP_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LASTMILE_AI_MCP_AGENT_ENDPOINT = _val
        break
_LASTMILE_AI_MCP_AGENT_AVAILABLE = bool(_LASTMILE_AI_MCP_AGENT_ENDPOINT)
_LASTMILE_AI_MCP_AGENT_IMPORT_ERROR = None if _LASTMILE_AI_MCP_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mcp-agent adapter"
)


_logger = logging.getLogger("oktimas.lastmile_ai_mcp_agent")


def is_lastmile_ai_mcp_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LASTMILE_AI_MCP_AGENT_AVAILABLE


def lastmile_ai_mcp_agent_memory_add(text: str, namespace: str = "lastmile_ai_mcp_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lastmile_ai_mcp_agent_memory_search(query: str, namespace: str = "lastmile_ai_mcp_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lastmile_ai_mcp_agent_get_info() -> dict:
    """Return mcp-agent integration info for discovery/registry."""
    return {
        "name": "mcp-agent",
        "repo": "https://github.com/lastmile-ai/mcp-agent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _LASTMILE_AI_MCP_AGENT_AVAILABLE,
        "load_error": _LASTMILE_AI_MCP_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lastmile_ai_mcp_agent_available",
            "lastmile_ai_mcp_agent_memory_add",
            "lastmile_ai_mcp_agent_memory_search",
        ],
    }


__all__ = [
    "is_lastmile_ai_mcp_agent_available",
    "lastmile_ai_mcp_agent_memory_add",
    "lastmile_ai_mcp_agent_memory_search",
    "lastmile_ai_mcp_agent_get_info",
]

if _LASTMILE_AI_MCP_AGENT_AVAILABLE:
    _logger.info("mcp-agent adapter configured")
else:
    _logger.debug("mcp-agent adapter not configured")
