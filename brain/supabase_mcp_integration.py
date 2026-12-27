"""Supabase MCP integration for OKTIMAS.

Supabase MCP (Apache-2.0) [B135] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/supabase/mcp

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUPABASE_MCP_URL',)
_SUPABASE_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPABASE_MCP_ENDPOINT = _val
        break
_SUPABASE_MCP_AVAILABLE = bool(_SUPABASE_MCP_ENDPOINT)
_SUPABASE_MCP_IMPORT_ERROR = None if _SUPABASE_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Supabase MCP adapter"
)


_logger = logging.getLogger("oktimas.supabase_mcp")


def is_supabase_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPABASE_MCP_AVAILABLE


def supabase_mcp_memory_add(text: str, namespace: str = "supabase_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Supabase MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def supabase_mcp_memory_search(query: str, namespace: str = "supabase_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Supabase MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def supabase_mcp_get_info() -> dict:
    """Return Supabase MCP integration info for discovery/registry."""
    return {
        "name": "Supabase MCP",
        "repo": "https://github.com/supabase/mcp",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SUPABASE_MCP_AVAILABLE,
        "load_error": _SUPABASE_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_supabase_mcp_available",
            "supabase_mcp_memory_add",
            "supabase_mcp_memory_search",
        ],
    }


__all__ = [
    "is_supabase_mcp_available",
    "supabase_mcp_memory_add",
    "supabase_mcp_memory_search",
    "supabase_mcp_get_info",
]

if _SUPABASE_MCP_AVAILABLE:
    _logger.info("Supabase MCP adapter configured")
else:
    _logger.debug("Supabase MCP adapter not configured")
