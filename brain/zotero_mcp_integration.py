"""zotero-mcp integration for OKTIMAS.

zotero-mcp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/54yyyu/zotero-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZOTERO_MCP_URL',)
_ZOTERO_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZOTERO_MCP_ENDPOINT = _val
        break
_ZOTERO_MCP_AVAILABLE = bool(_ZOTERO_MCP_ENDPOINT)
_ZOTERO_MCP_IMPORT_ERROR = None if _ZOTERO_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zotero-mcp adapter"
)


_logger = logging.getLogger("oktimas.zotero_mcp")


def is_zotero_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZOTERO_MCP_AVAILABLE


def zotero_mcp_memory_add(text: str, namespace: str = "zotero_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the zotero-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zotero_mcp_memory_search(query: str, namespace: str = "zotero_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for zotero-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zotero_mcp_get_info() -> dict:
    """Return zotero-mcp integration info for discovery/registry."""
    return {
        "name": "zotero-mcp",
        "repo": "https://github.com/54yyyu/zotero-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZOTERO_MCP_AVAILABLE,
        "load_error": _ZOTERO_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zotero_mcp_available",
            "zotero_mcp_memory_add",
            "zotero_mcp_memory_search",
        ],
    }


__all__ = [
    "is_zotero_mcp_available",
    "zotero_mcp_memory_add",
    "zotero_mcp_memory_search",
    "zotero_mcp_get_info",
]

if _ZOTERO_MCP_AVAILABLE:
    _logger.info("zotero-mcp adapter configured")
else:
    _logger.debug("zotero-mcp adapter not configured")
