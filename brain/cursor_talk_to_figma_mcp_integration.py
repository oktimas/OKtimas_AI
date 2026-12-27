"""cursor-talk-to-figma-mcp integration for OKTIMAS.

cursor-talk-to-figma-mcp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/grab/cursor-talk-to-figma-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CURSOR_TALK_TO_FIGMA_MCP_URL',)
_CURSOR_TALK_TO_FIGMA_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CURSOR_TALK_TO_FIGMA_MCP_ENDPOINT = _val
        break
_CURSOR_TALK_TO_FIGMA_MCP_AVAILABLE = bool(_CURSOR_TALK_TO_FIGMA_MCP_ENDPOINT)
_CURSOR_TALK_TO_FIGMA_MCP_IMPORT_ERROR = None if _CURSOR_TALK_TO_FIGMA_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cursor-talk-to-figma-mcp adapter"
)


_logger = logging.getLogger("oktimas.cursor_talk_to_figma_mcp")


def is_cursor_talk_to_figma_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CURSOR_TALK_TO_FIGMA_MCP_AVAILABLE


def cursor_talk_to_figma_mcp_memory_add(text: str, namespace: str = "cursor_talk_to_figma_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the cursor-talk-to-figma-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cursor_talk_to_figma_mcp_memory_search(query: str, namespace: str = "cursor_talk_to_figma_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for cursor-talk-to-figma-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cursor_talk_to_figma_mcp_get_info() -> dict:
    """Return cursor-talk-to-figma-mcp integration info for discovery/registry."""
    return {
        "name": "cursor-talk-to-figma-mcp",
        "repo": "https://github.com/grab/cursor-talk-to-figma-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _CURSOR_TALK_TO_FIGMA_MCP_AVAILABLE,
        "load_error": _CURSOR_TALK_TO_FIGMA_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cursor_talk_to_figma_mcp_available",
            "cursor_talk_to_figma_mcp_memory_add",
            "cursor_talk_to_figma_mcp_memory_search",
        ],
    }


__all__ = [
    "is_cursor_talk_to_figma_mcp_available",
    "cursor_talk_to_figma_mcp_memory_add",
    "cursor_talk_to_figma_mcp_memory_search",
    "cursor_talk_to_figma_mcp_get_info",
]

if _CURSOR_TALK_TO_FIGMA_MCP_AVAILABLE:
    _logger.info("cursor-talk-to-figma-mcp adapter configured")
else:
    _logger.debug("cursor-talk-to-figma-mcp adapter not configured")
