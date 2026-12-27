"""Windows-MCP integration for OKTIMAS.

Windows-MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cursortouch/windows-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WINDOWS_MCP_URL',)
_WINDOWS_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WINDOWS_MCP_ENDPOINT = _val
        break
_WINDOWS_MCP_AVAILABLE = bool(_WINDOWS_MCP_ENDPOINT)
_WINDOWS_MCP_IMPORT_ERROR = None if _WINDOWS_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Windows-MCP adapter"
)


_logger = logging.getLogger("oktimas.windows_mcp")


def is_windows_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WINDOWS_MCP_AVAILABLE


def windows_mcp_memory_add(text: str, namespace: str = "windows_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Windows-MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def windows_mcp_memory_search(query: str, namespace: str = "windows_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Windows-MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def windows_mcp_get_info() -> dict:
    """Return Windows-MCP integration info for discovery/registry."""
    return {
        "name": "Windows-MCP",
        "repo": "https://github.com/cursortouch/windows-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _WINDOWS_MCP_AVAILABLE,
        "load_error": _WINDOWS_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_windows_mcp_available",
            "windows_mcp_memory_add",
            "windows_mcp_memory_search",
        ],
    }


__all__ = [
    "is_windows_mcp_available",
    "windows_mcp_memory_add",
    "windows_mcp_memory_search",
    "windows_mcp_get_info",
]

if _WINDOWS_MCP_AVAILABLE:
    _logger.info("Windows-MCP adapter configured")
else:
    _logger.debug("Windows-MCP adapter not configured")
