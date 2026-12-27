"""mobile-mcp integration for OKTIMAS.

mobile-mcp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mobile-next/mobile-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOBILE_MCP_URL',)
_MOBILE_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOBILE_MCP_ENDPOINT = _val
        break
_MOBILE_MCP_AVAILABLE = bool(_MOBILE_MCP_ENDPOINT)
_MOBILE_MCP_IMPORT_ERROR = None if _MOBILE_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mobile-mcp adapter"
)


_logger = logging.getLogger("oktimas.mobile_mcp")


def is_mobile_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOBILE_MCP_AVAILABLE


def mobile_mcp_memory_add(text: str, namespace: str = "mobile_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the mobile-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mobile_mcp_memory_search(query: str, namespace: str = "mobile_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for mobile-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mobile_mcp_get_info() -> dict:
    """Return mobile-mcp integration info for discovery/registry."""
    return {
        "name": "mobile-mcp",
        "repo": "https://github.com/mobile-next/mobile-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOBILE_MCP_AVAILABLE,
        "load_error": _MOBILE_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mobile_mcp_available",
            "mobile_mcp_memory_add",
            "mobile_mcp_memory_search",
        ],
    }


__all__ = [
    "is_mobile_mcp_available",
    "mobile_mcp_memory_add",
    "mobile_mcp_memory_search",
    "mobile_mcp_get_info",
]

if _MOBILE_MCP_AVAILABLE:
    _logger.info("mobile-mcp adapter configured")
else:
    _logger.debug("mobile-mcp adapter not configured")
