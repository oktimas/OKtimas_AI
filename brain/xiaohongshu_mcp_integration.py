"""xiaohongshu-mcp integration for OKTIMAS.

xiaohongshu-mcp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xpzouying/xiaohongshu-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XIAOHONGSHU_MCP_URL',)
_XIAOHONGSHU_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XIAOHONGSHU_MCP_ENDPOINT = _val
        break
_XIAOHONGSHU_MCP_AVAILABLE = bool(_XIAOHONGSHU_MCP_ENDPOINT)
_XIAOHONGSHU_MCP_IMPORT_ERROR = None if _XIAOHONGSHU_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the xiaohongshu-mcp adapter"
)


_logger = logging.getLogger("oktimas.xiaohongshu_mcp")


def is_xiaohongshu_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XIAOHONGSHU_MCP_AVAILABLE


def xiaohongshu_mcp_memory_add(text: str, namespace: str = "xiaohongshu_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the xiaohongshu-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xiaohongshu_mcp_memory_search(query: str, namespace: str = "xiaohongshu_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for xiaohongshu-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xiaohongshu_mcp_get_info() -> dict:
    """Return xiaohongshu-mcp integration info for discovery/registry."""
    return {
        "name": "xiaohongshu-mcp",
        "repo": "https://github.com/xpzouying/xiaohongshu-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _XIAOHONGSHU_MCP_AVAILABLE,
        "load_error": _XIAOHONGSHU_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xiaohongshu_mcp_available",
            "xiaohongshu_mcp_memory_add",
            "xiaohongshu_mcp_memory_search",
        ],
    }


__all__ = [
    "is_xiaohongshu_mcp_available",
    "xiaohongshu_mcp_memory_add",
    "xiaohongshu_mcp_memory_search",
    "xiaohongshu_mcp_get_info",
]

if _XIAOHONGSHU_MCP_AVAILABLE:
    _logger.info("xiaohongshu-mcp adapter configured")
else:
    _logger.debug("xiaohongshu-mcp adapter not configured")
