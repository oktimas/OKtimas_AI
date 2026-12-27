"""Medium CRM MCP integration for OKTIMAS.

Medium CRM MCP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Medium/medium-api-docs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEDIUM_CRM_MCP_URL',)
_MEDIUM_CRM_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEDIUM_CRM_MCP_ENDPOINT = _val
        break
_MEDIUM_CRM_MCP_AVAILABLE = bool(_MEDIUM_CRM_MCP_ENDPOINT)
_MEDIUM_CRM_MCP_IMPORT_ERROR = None if _MEDIUM_CRM_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Medium CRM MCP adapter"
)


_logger = logging.getLogger("oktimas.medium_crm_mcp")


def is_medium_crm_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEDIUM_CRM_MCP_AVAILABLE


def medium_crm_mcp_memory_add(text: str, namespace: str = "medium_crm_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the Medium CRM MCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def medium_crm_mcp_memory_search(query: str, namespace: str = "medium_crm_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for Medium CRM MCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def medium_crm_mcp_get_info() -> dict:
    """Return Medium CRM MCP integration info for discovery/registry."""
    return {
        "name": "Medium CRM MCP",
        "repo": "https://github.com/Medium/medium-api-docs",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEDIUM_CRM_MCP_AVAILABLE,
        "load_error": _MEDIUM_CRM_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_medium_crm_mcp_available",
            "medium_crm_mcp_memory_add",
            "medium_crm_mcp_memory_search",
        ],
    }


__all__ = [
    "is_medium_crm_mcp_available",
    "medium_crm_mcp_memory_add",
    "medium_crm_mcp_memory_search",
    "medium_crm_mcp_get_info",
]

if _MEDIUM_CRM_MCP_AVAILABLE:
    _logger.info("Medium CRM MCP adapter configured")
else:
    _logger.debug("Medium CRM MCP adapter not configured")
