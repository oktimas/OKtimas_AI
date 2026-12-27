"""Perplexity MCP integration for OKTIMAS.

Perplexity MCP (unverified) [603] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/perplexityai/modelcontextprotocol

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PERPLEXITY_MCP_URL',)
_PERPLEXITY_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PERPLEXITY_MCP_ENDPOINT = _val
        break
_PERPLEXITY_MCP_AVAILABLE = bool(_PERPLEXITY_MCP_ENDPOINT)
_PERPLEXITY_MCP_IMPORT_ERROR = None if _PERPLEXITY_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Perplexity MCP adapter"
)


_logger = logging.getLogger("oktimas.perplexity_mcp")


def is_perplexity_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PERPLEXITY_MCP_AVAILABLE


def perplexity_mcp_memory_add(text: str, namespace: str = "perplexity_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Perplexity MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def perplexity_mcp_memory_search(query: str, namespace: str = "perplexity_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Perplexity MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def perplexity_mcp_get_info() -> dict:
    """Return Perplexity MCP integration info for discovery/registry."""
    return {
        "name": "Perplexity MCP",
        "repo": "https://github.com/perplexityai/modelcontextprotocol",
        "license": "unverified",
        "kind": "adapter",
        "available": _PERPLEXITY_MCP_AVAILABLE,
        "load_error": _PERPLEXITY_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_perplexity_mcp_available",
            "perplexity_mcp_memory_add",
            "perplexity_mcp_memory_search",
        ],
    }


__all__ = [
    "is_perplexity_mcp_available",
    "perplexity_mcp_memory_add",
    "perplexity_mcp_memory_search",
    "perplexity_mcp_get_info",
]

if _PERPLEXITY_MCP_AVAILABLE:
    _logger.info("Perplexity MCP adapter configured")
else:
    _logger.debug("Perplexity MCP adapter not configured")
