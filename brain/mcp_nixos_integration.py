"""mcp-nixos integration for OKTIMAS.

mcp-nixos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/utensils/mcp-nixos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_NIXOS_URL',)
_MCP_NIXOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_NIXOS_ENDPOINT = _val
        break
_MCP_NIXOS_AVAILABLE = bool(_MCP_NIXOS_ENDPOINT)
_MCP_NIXOS_IMPORT_ERROR = None if _MCP_NIXOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mcp-nixos adapter"
)


_logger = logging.getLogger("oktimas.mcp_nixos")


def is_mcp_nixos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_NIXOS_AVAILABLE


def mcp_nixos_memory_add(text: str, namespace: str = "mcp_nixos") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-nixos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_nixos_memory_search(query: str, namespace: str = "mcp_nixos", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-nixos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_nixos_get_info() -> dict:
    """Return mcp-nixos integration info for discovery/registry."""
    return {
        "name": "mcp-nixos",
        "repo": "https://github.com/utensils/mcp-nixos",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCP_NIXOS_AVAILABLE,
        "load_error": _MCP_NIXOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_nixos_available",
            "mcp_nixos_memory_add",
            "mcp_nixos_memory_search",
        ],
    }


__all__ = [
    "is_mcp_nixos_available",
    "mcp_nixos_memory_add",
    "mcp_nixos_memory_search",
    "mcp_nixos_get_info",
]

if _MCP_NIXOS_AVAILABLE:
    _logger.info("mcp-nixos adapter configured")
else:
    _logger.debug("mcp-nixos adapter not configured")
