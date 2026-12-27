"""Meta AI MCP integration for OKTIMAS.

Meta AI MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sefatrafeen/meta-ai-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('META_AI_MCP_URL',)
_META_AI_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _META_AI_MCP_ENDPOINT = _val
        break
_META_AI_MCP_AVAILABLE = bool(_META_AI_MCP_ENDPOINT)
_META_AI_MCP_IMPORT_ERROR = None if _META_AI_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Meta AI MCP adapter"
)


_logger = logging.getLogger("oktimas.meta_ai_mcp")


def is_meta_ai_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _META_AI_MCP_AVAILABLE


def meta_ai_mcp_memory_add(text: str, namespace: str = "meta_ai_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Meta AI MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def meta_ai_mcp_memory_search(query: str, namespace: str = "meta_ai_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Meta AI MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def meta_ai_mcp_get_info() -> dict:
    """Return Meta AI MCP integration info for discovery/registry."""
    return {
        "name": "Meta AI MCP",
        "repo": "https://github.com/sefatrafeen/meta-ai-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _META_AI_MCP_AVAILABLE,
        "load_error": _META_AI_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_meta_ai_mcp_available",
            "meta_ai_mcp_memory_add",
            "meta_ai_mcp_memory_search",
        ],
    }


__all__ = [
    "is_meta_ai_mcp_available",
    "meta_ai_mcp_memory_add",
    "meta_ai_mcp_memory_search",
    "meta_ai_mcp_get_info",
]

if _META_AI_MCP_AVAILABLE:
    _logger.info("Meta AI MCP adapter configured")
else:
    _logger.debug("Meta AI MCP adapter not configured")
