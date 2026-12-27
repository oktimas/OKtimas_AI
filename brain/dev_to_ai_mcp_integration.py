"""Dev.to AI MCP integration for OKTIMAS.

Dev.to AI MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/brennhill/kaboom-browser-ai-devtools-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEV_TO_AI_MCP_URL',)
_DEV_TO_AI_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEV_TO_AI_MCP_ENDPOINT = _val
        break
_DEV_TO_AI_MCP_AVAILABLE = bool(_DEV_TO_AI_MCP_ENDPOINT)
_DEV_TO_AI_MCP_IMPORT_ERROR = None if _DEV_TO_AI_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dev.to AI MCP adapter"
)


_logger = logging.getLogger("oktimas.dev_to_ai_mcp")


def is_dev_to_ai_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEV_TO_AI_MCP_AVAILABLE


def dev_to_ai_mcp_memory_add(text: str, namespace: str = "dev_to_ai_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Dev.to AI MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dev_to_ai_mcp_memory_search(query: str, namespace: str = "dev_to_ai_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Dev.to AI MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dev_to_ai_mcp_get_info() -> dict:
    """Return Dev.to AI MCP integration info for discovery/registry."""
    return {
        "name": "Dev.to AI MCP",
        "repo": "https://github.com/brennhill/kaboom-browser-ai-devtools-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEV_TO_AI_MCP_AVAILABLE,
        "load_error": _DEV_TO_AI_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dev_to_ai_mcp_available",
            "dev_to_ai_mcp_memory_add",
            "dev_to_ai_mcp_memory_search",
        ],
    }


__all__ = [
    "is_dev_to_ai_mcp_available",
    "dev_to_ai_mcp_memory_add",
    "dev_to_ai_mcp_memory_search",
    "dev_to_ai_mcp_get_info",
]

if _DEV_TO_AI_MCP_AVAILABLE:
    _logger.info("Dev.to AI MCP adapter configured")
else:
    _logger.debug("Dev.to AI MCP adapter not configured")
