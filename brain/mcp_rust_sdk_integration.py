"""MCP Rust SDK integration for OKTIMAS.

MCP Rust SDK (MIT) [B129] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelcontextprotocol/rust-sdk

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCP_RUST_DIR',)
_MCP_RUST_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCP_RUST_SDK_ENDPOINT = _val
        break
_MCP_RUST_SDK_AVAILABLE = bool(_MCP_RUST_SDK_ENDPOINT)
_MCP_RUST_SDK_IMPORT_ERROR = None if _MCP_RUST_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MCP Rust SDK adapter"
)


_logger = logging.getLogger("oktimas.mcp_rust_sdk")


def is_mcp_rust_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCP_RUST_SDK_AVAILABLE


def mcp_rust_sdk_memory_add(text: str, namespace: str = "mcp_rust_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the MCP Rust SDK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_rust_sdk_memory_search(query: str, namespace: str = "mcp_rust_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for MCP Rust SDK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_rust_sdk_get_info() -> dict:
    """Return MCP Rust SDK integration info for discovery/registry."""
    return {
        "name": "MCP Rust SDK",
        "repo": "https://github.com/modelcontextprotocol/rust-sdk",
        "license": "MIT",
        "kind": "adapter",
        "available": _MCP_RUST_SDK_AVAILABLE,
        "load_error": _MCP_RUST_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mcp_rust_sdk_available",
            "mcp_rust_sdk_memory_add",
            "mcp_rust_sdk_memory_search",
        ],
    }


__all__ = [
    "is_mcp_rust_sdk_available",
    "mcp_rust_sdk_memory_add",
    "mcp_rust_sdk_memory_search",
    "mcp_rust_sdk_get_info",
]

if _MCP_RUST_SDK_AVAILABLE:
    _logger.info("MCP Rust SDK adapter configured")
else:
    _logger.debug("MCP Rust SDK adapter not configured")
