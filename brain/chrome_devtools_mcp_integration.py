"""Chrome DevTools MCP integration for OKTIMAS.

Chrome DevTools MCP (unverified) [598] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ChromeDevTools/chrome-devtools-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHROME_DEVTOOLS_MCP_URL',)
_CHROME_DEVTOOLS_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHROME_DEVTOOLS_MCP_ENDPOINT = _val
        break
_CHROME_DEVTOOLS_MCP_AVAILABLE = bool(_CHROME_DEVTOOLS_MCP_ENDPOINT)
_CHROME_DEVTOOLS_MCP_IMPORT_ERROR = None if _CHROME_DEVTOOLS_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Chrome DevTools MCP adapter"
)


_logger = logging.getLogger("oktimas.chrome_devtools_mcp")


def is_chrome_devtools_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHROME_DEVTOOLS_MCP_AVAILABLE


def chrome_devtools_mcp_memory_add(text: str, namespace: str = "chrome_devtools_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Chrome DevTools MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chrome_devtools_mcp_memory_search(query: str, namespace: str = "chrome_devtools_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Chrome DevTools MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chrome_devtools_mcp_get_info() -> dict:
    """Return Chrome DevTools MCP integration info for discovery/registry."""
    return {
        "name": "Chrome DevTools MCP",
        "repo": "https://github.com/ChromeDevTools/chrome-devtools-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHROME_DEVTOOLS_MCP_AVAILABLE,
        "load_error": _CHROME_DEVTOOLS_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chrome_devtools_mcp_available",
            "chrome_devtools_mcp_memory_add",
            "chrome_devtools_mcp_memory_search",
        ],
    }


__all__ = [
    "is_chrome_devtools_mcp_available",
    "chrome_devtools_mcp_memory_add",
    "chrome_devtools_mcp_memory_search",
    "chrome_devtools_mcp_get_info",
]

if _CHROME_DEVTOOLS_MCP_AVAILABLE:
    _logger.info("Chrome DevTools MCP adapter configured")
else:
    _logger.debug("Chrome DevTools MCP adapter not configured")
