"""Telegram MCP integration for OKTIMAS.

Telegram MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chigwell/telegram-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TELEGRAM_MCP_URL',)
_TELEGRAM_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TELEGRAM_MCP_ENDPOINT = _val
        break
_TELEGRAM_MCP_AVAILABLE = bool(_TELEGRAM_MCP_ENDPOINT)
_TELEGRAM_MCP_IMPORT_ERROR = None if _TELEGRAM_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Telegram MCP adapter"
)


_logger = logging.getLogger("oktimas.telegram_mcp")


def is_telegram_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TELEGRAM_MCP_AVAILABLE


def telegram_mcp_memory_add(text: str, namespace: str = "telegram_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Telegram MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def telegram_mcp_memory_search(query: str, namespace: str = "telegram_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Telegram MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def telegram_mcp_get_info() -> dict:
    """Return Telegram MCP integration info for discovery/registry."""
    return {
        "name": "Telegram MCP",
        "repo": "https://github.com/chigwell/telegram-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _TELEGRAM_MCP_AVAILABLE,
        "load_error": _TELEGRAM_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_telegram_mcp_available",
            "telegram_mcp_memory_add",
            "telegram_mcp_memory_search",
        ],
    }


__all__ = [
    "is_telegram_mcp_available",
    "telegram_mcp_memory_add",
    "telegram_mcp_memory_search",
    "telegram_mcp_get_info",
]

if _TELEGRAM_MCP_AVAILABLE:
    _logger.info("Telegram MCP adapter configured")
else:
    _logger.debug("Telegram MCP adapter not configured")
