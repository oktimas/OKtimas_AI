"""Browserbase MCP integration for OKTIMAS.

Browserbase MCP (unverified) [599] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/browserbase/mcp-server-browserbase

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BROWSERBASE_MCP_URL',)
_BROWSERBASE_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BROWSERBASE_MCP_ENDPOINT = _val
        break
_BROWSERBASE_MCP_AVAILABLE = bool(_BROWSERBASE_MCP_ENDPOINT)
_BROWSERBASE_MCP_IMPORT_ERROR = None if _BROWSERBASE_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Browserbase MCP adapter"
)


_logger = logging.getLogger("oktimas.browserbase_mcp")


def is_browserbase_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BROWSERBASE_MCP_AVAILABLE


def browserbase_mcp_memory_add(text: str, namespace: str = "browserbase_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Browserbase MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def browserbase_mcp_memory_search(query: str, namespace: str = "browserbase_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Browserbase MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def browserbase_mcp_get_info() -> dict:
    """Return Browserbase MCP integration info for discovery/registry."""
    return {
        "name": "Browserbase MCP",
        "repo": "https://github.com/browserbase/mcp-server-browserbase",
        "license": "unverified",
        "kind": "adapter",
        "available": _BROWSERBASE_MCP_AVAILABLE,
        "load_error": _BROWSERBASE_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_browserbase_mcp_available",
            "browserbase_mcp_memory_add",
            "browserbase_mcp_memory_search",
        ],
    }


__all__ = [
    "is_browserbase_mcp_available",
    "browserbase_mcp_memory_add",
    "browserbase_mcp_memory_search",
    "browserbase_mcp_get_info",
]

if _BROWSERBASE_MCP_AVAILABLE:
    _logger.info("Browserbase MCP adapter configured")
else:
    _logger.debug("Browserbase MCP adapter not configured")
