"""playwright-mcp integration for OKTIMAS.

playwright-mcp (unverified) [1528] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/playwright-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PLAYWRIGHT_MCP_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLAYWRIGHT_MCP_2_ENDPOINT = _val
        break
_PLAYWRIGHT_MCP_2_AVAILABLE = bool(_PLAYWRIGHT_MCP_2_ENDPOINT)
_PLAYWRIGHT_MCP_2_IMPORT_ERROR = None if _PLAYWRIGHT_MCP_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the playwright-mcp adapter"
)


_logger = logging.getLogger("oktimas.playwright_mcp_2")


def is_playwright_mcp_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLAYWRIGHT_MCP_2_AVAILABLE


def playwright_mcp_2_memory_add(text: str, namespace: str = "playwright_mcp_2") -> str:
    """Store a note in the OKTIMAS memory layer under the playwright-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def playwright_mcp_2_memory_search(query: str, namespace: str = "playwright_mcp_2", k: int = 3) -> list:
    """Search OKTIMAS memory for playwright-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def playwright_mcp_2_get_info() -> dict:
    """Return playwright-mcp integration info for discovery/registry."""
    return {
        "name": "playwright-mcp",
        "repo": "https://github.com/microsoft/playwright-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _PLAYWRIGHT_MCP_2_AVAILABLE,
        "load_error": _PLAYWRIGHT_MCP_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_playwright_mcp_2_available",
            "playwright_mcp_2_memory_add",
            "playwright_mcp_2_memory_search",
        ],
    }


__all__ = [
    "is_playwright_mcp_2_available",
    "playwright_mcp_2_memory_add",
    "playwright_mcp_2_memory_search",
    "playwright_mcp_2_get_info",
]

if _PLAYWRIGHT_MCP_2_AVAILABLE:
    _logger.info("playwright-mcp adapter configured")
else:
    _logger.debug("playwright-mcp adapter not configured")
