"""Browser MCP integration for OKTIMAS.

Browser MCP (Apache-2.0) [B143] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BrowserMCP/mcp

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BROWSER_MCP_URL',)
_BROWSER_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BROWSER_MCP_ENDPOINT = _val
        break
_BROWSER_MCP_AVAILABLE = bool(_BROWSER_MCP_ENDPOINT)
_BROWSER_MCP_IMPORT_ERROR = None if _BROWSER_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Browser MCP adapter"
)


_logger = logging.getLogger("oktimas.browser_mcp")


def is_browser_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BROWSER_MCP_AVAILABLE


def browser_mcp_memory_add(text: str, namespace: str = "browser_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Browser MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def browser_mcp_memory_search(query: str, namespace: str = "browser_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Browser MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def browser_mcp_get_info() -> dict:
    """Return Browser MCP integration info for discovery/registry."""
    return {
        "name": "Browser MCP",
        "repo": "https://github.com/BrowserMCP/mcp",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _BROWSER_MCP_AVAILABLE,
        "load_error": _BROWSER_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_browser_mcp_available",
            "browser_mcp_memory_add",
            "browser_mcp_memory_search",
        ],
    }


__all__ = [
    "is_browser_mcp_available",
    "browser_mcp_memory_add",
    "browser_mcp_memory_search",
    "browser_mcp_get_info",
]

if _BROWSER_MCP_AVAILABLE:
    _logger.info("Browser MCP adapter configured")
else:
    _logger.debug("Browser MCP adapter not configured")
