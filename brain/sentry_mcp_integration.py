"""Sentry MCP integration for OKTIMAS.

Sentry MCP (unverified) [604] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getsentry/toolkit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SENTRY_MCP_URL',)
_SENTRY_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SENTRY_MCP_ENDPOINT = _val
        break
_SENTRY_MCP_AVAILABLE = bool(_SENTRY_MCP_ENDPOINT)
_SENTRY_MCP_IMPORT_ERROR = None if _SENTRY_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Sentry MCP adapter"
)


_logger = logging.getLogger("oktimas.sentry_mcp")


def is_sentry_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SENTRY_MCP_AVAILABLE


def sentry_mcp_memory_add(text: str, namespace: str = "sentry_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Sentry MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sentry_mcp_memory_search(query: str, namespace: str = "sentry_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Sentry MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sentry_mcp_get_info() -> dict:
    """Return Sentry MCP integration info for discovery/registry."""
    return {
        "name": "Sentry MCP",
        "repo": "https://github.com/getsentry/toolkit",
        "license": "unverified",
        "kind": "adapter",
        "available": _SENTRY_MCP_AVAILABLE,
        "load_error": _SENTRY_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sentry_mcp_available",
            "sentry_mcp_memory_add",
            "sentry_mcp_memory_search",
        ],
    }


__all__ = [
    "is_sentry_mcp_available",
    "sentry_mcp_memory_add",
    "sentry_mcp_memory_search",
    "sentry_mcp_get_info",
]

if _SENTRY_MCP_AVAILABLE:
    _logger.info("Sentry MCP adapter configured")
else:
    _logger.debug("Sentry MCP adapter not configured")
