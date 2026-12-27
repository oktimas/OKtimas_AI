"""Figma-Context-MCP integration for OKTIMAS.

Figma-Context-MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GLips/Figma-Context-MCP

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FIGMA_CONTEXT_MCP_URL',)
_FIGMA_CONTEXT_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIGMA_CONTEXT_MCP_ENDPOINT = _val
        break
_FIGMA_CONTEXT_MCP_AVAILABLE = bool(_FIGMA_CONTEXT_MCP_ENDPOINT)
_FIGMA_CONTEXT_MCP_IMPORT_ERROR = None if _FIGMA_CONTEXT_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Figma-Context-MCP adapter"
)


_logger = logging.getLogger("oktimas.figma_context_mcp")


def is_figma_context_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIGMA_CONTEXT_MCP_AVAILABLE


def figma_context_mcp_memory_add(text: str, namespace: str = "figma_context_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Figma-Context-MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def figma_context_mcp_memory_search(query: str, namespace: str = "figma_context_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Figma-Context-MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def figma_context_mcp_get_info() -> dict:
    """Return Figma-Context-MCP integration info for discovery/registry."""
    return {
        "name": "Figma-Context-MCP",
        "repo": "https://github.com/GLips/Figma-Context-MCP",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIGMA_CONTEXT_MCP_AVAILABLE,
        "load_error": _FIGMA_CONTEXT_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_figma_context_mcp_available",
            "figma_context_mcp_memory_add",
            "figma_context_mcp_memory_search",
        ],
    }


__all__ = [
    "is_figma_context_mcp_available",
    "figma_context_mcp_memory_add",
    "figma_context_mcp_memory_search",
    "figma_context_mcp_get_info",
]

if _FIGMA_CONTEXT_MCP_AVAILABLE:
    _logger.info("Figma-Context-MCP adapter configured")
else:
    _logger.debug("Figma-Context-MCP adapter not configured")
