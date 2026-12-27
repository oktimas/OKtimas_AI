"""apple-docs-mcp integration for OKTIMAS.

apple-docs-mcp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kimsungwhee/apple-docs-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APPLE_DOCS_MCP_URL',)
_APPLE_DOCS_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APPLE_DOCS_MCP_ENDPOINT = _val
        break
_APPLE_DOCS_MCP_AVAILABLE = bool(_APPLE_DOCS_MCP_ENDPOINT)
_APPLE_DOCS_MCP_IMPORT_ERROR = None if _APPLE_DOCS_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the apple-docs-mcp adapter"
)


_logger = logging.getLogger("oktimas.apple_docs_mcp")


def is_apple_docs_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APPLE_DOCS_MCP_AVAILABLE


def apple_docs_mcp_memory_add(text: str, namespace: str = "apple_docs_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the apple-docs-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def apple_docs_mcp_memory_search(query: str, namespace: str = "apple_docs_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for apple-docs-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def apple_docs_mcp_get_info() -> dict:
    """Return apple-docs-mcp integration info for discovery/registry."""
    return {
        "name": "apple-docs-mcp",
        "repo": "https://github.com/kimsungwhee/apple-docs-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _APPLE_DOCS_MCP_AVAILABLE,
        "load_error": _APPLE_DOCS_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_apple_docs_mcp_available",
            "apple_docs_mcp_memory_add",
            "apple_docs_mcp_memory_search",
        ],
    }


__all__ = [
    "is_apple_docs_mcp_available",
    "apple_docs_mcp_memory_add",
    "apple_docs_mcp_memory_search",
    "apple_docs_mcp_get_info",
]

if _APPLE_DOCS_MCP_AVAILABLE:
    _logger.info("apple-docs-mcp adapter configured")
else:
    _logger.debug("apple-docs-mcp adapter not configured")
