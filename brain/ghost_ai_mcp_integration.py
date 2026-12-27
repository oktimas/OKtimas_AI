"""Ghost AI MCP integration for OKTIMAS.

Ghost AI MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/samir12218415/ghostmap-v2-ai-augmented-recon-framework-with-mcp-and-cve-pipeline

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GHOST_AI_MCP_URL',)
_GHOST_AI_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GHOST_AI_MCP_ENDPOINT = _val
        break
_GHOST_AI_MCP_AVAILABLE = bool(_GHOST_AI_MCP_ENDPOINT)
_GHOST_AI_MCP_IMPORT_ERROR = None if _GHOST_AI_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ghost AI MCP adapter"
)


_logger = logging.getLogger("oktimas.ghost_ai_mcp")


def is_ghost_ai_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GHOST_AI_MCP_AVAILABLE


def ghost_ai_mcp_memory_add(text: str, namespace: str = "ghost_ai_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Ghost AI MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ghost_ai_mcp_memory_search(query: str, namespace: str = "ghost_ai_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Ghost AI MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ghost_ai_mcp_get_info() -> dict:
    """Return Ghost AI MCP integration info for discovery/registry."""
    return {
        "name": "Ghost AI MCP",
        "repo": "https://github.com/samir12218415/ghostmap-v2-ai-augmented-recon-framework-with-mcp-and-cve-pipeline",
        "license": "unverified",
        "kind": "adapter",
        "available": _GHOST_AI_MCP_AVAILABLE,
        "load_error": _GHOST_AI_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ghost_ai_mcp_available",
            "ghost_ai_mcp_memory_add",
            "ghost_ai_mcp_memory_search",
        ],
    }


__all__ = [
    "is_ghost_ai_mcp_available",
    "ghost_ai_mcp_memory_add",
    "ghost_ai_mcp_memory_search",
    "ghost_ai_mcp_get_info",
]

if _GHOST_AI_MCP_AVAILABLE:
    _logger.info("Ghost AI MCP adapter configured")
else:
    _logger.debug("Ghost AI MCP adapter not configured")
