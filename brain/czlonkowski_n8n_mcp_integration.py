"""n8n-mcp integration for OKTIMAS.

n8n-mcp (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/czlonkowski/n8n-mcp

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CZLONKOWSKI_N8N_MCP_URL',)
_CZLONKOWSKI_N8N_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CZLONKOWSKI_N8N_MCP_ENDPOINT = _val
        break
_CZLONKOWSKI_N8N_MCP_AVAILABLE = bool(_CZLONKOWSKI_N8N_MCP_ENDPOINT)
_CZLONKOWSKI_N8N_MCP_IMPORT_ERROR = None if _CZLONKOWSKI_N8N_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the n8n-mcp adapter"
)


_logger = logging.getLogger("oktimas.czlonkowski_n8n_mcp")


def is_czlonkowski_n8n_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CZLONKOWSKI_N8N_MCP_AVAILABLE


def czlonkowski_n8n_mcp_memory_add(text: str, namespace: str = "czlonkowski_n8n_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the n8n-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def czlonkowski_n8n_mcp_memory_search(query: str, namespace: str = "czlonkowski_n8n_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for n8n-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def czlonkowski_n8n_mcp_get_info() -> dict:
    """Return n8n-mcp integration info for discovery/registry."""
    return {
        "name": "n8n-mcp",
        "repo": "https://github.com/czlonkowski/n8n-mcp",
        "license": "MIT",
        "kind": "adapter",
        "available": _CZLONKOWSKI_N8N_MCP_AVAILABLE,
        "load_error": _CZLONKOWSKI_N8N_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_czlonkowski_n8n_mcp_available",
            "czlonkowski_n8n_mcp_memory_add",
            "czlonkowski_n8n_mcp_memory_search",
        ],
    }


__all__ = [
    "is_czlonkowski_n8n_mcp_available",
    "czlonkowski_n8n_mcp_memory_add",
    "czlonkowski_n8n_mcp_memory_search",
    "czlonkowski_n8n_mcp_get_info",
]

if _CZLONKOWSKI_N8N_MCP_AVAILABLE:
    _logger.info("n8n-mcp adapter configured")
else:
    _logger.debug("n8n-mcp adapter not configured")
