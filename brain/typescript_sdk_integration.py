"""mcp-ts-sdk integration for OKTIMAS.

mcp-ts-sdk (unverified) [1498] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelcontextprotocol/typescript-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TYPESCRIPT_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TYPESCRIPT_SDK_ENDPOINT = _val
        break
_TYPESCRIPT_SDK_AVAILABLE = bool(_TYPESCRIPT_SDK_ENDPOINT)
_TYPESCRIPT_SDK_IMPORT_ERROR = None if _TYPESCRIPT_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mcp-ts-sdk adapter"
)


_logger = logging.getLogger("oktimas.typescript_sdk")


def is_typescript_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TYPESCRIPT_SDK_AVAILABLE


def typescript_sdk_memory_add(text: str, namespace: str = "typescript_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-ts-sdk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def typescript_sdk_memory_search(query: str, namespace: str = "typescript_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-ts-sdk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def typescript_sdk_get_info() -> dict:
    """Return mcp-ts-sdk integration info for discovery/registry."""
    return {
        "name": "mcp-ts-sdk",
        "repo": "https://github.com/modelcontextprotocol/typescript-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _TYPESCRIPT_SDK_AVAILABLE,
        "load_error": _TYPESCRIPT_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_typescript_sdk_available",
            "typescript_sdk_memory_add",
            "typescript_sdk_memory_search",
        ],
    }


__all__ = [
    "is_typescript_sdk_available",
    "typescript_sdk_memory_add",
    "typescript_sdk_memory_search",
    "typescript_sdk_get_info",
]

if _TYPESCRIPT_SDK_AVAILABLE:
    _logger.info("mcp-ts-sdk adapter configured")
else:
    _logger.debug("mcp-ts-sdk adapter not configured")
