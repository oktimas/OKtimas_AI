"""mcp-spec integration for OKTIMAS.

mcp-spec (unverified) [1497] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelcontextprotocol/modelcontextprotocol

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MODELCONTEXTPROTOCOL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MODELCONTEXTPROTOCOL_ENDPOINT = _val
        break
_MODELCONTEXTPROTOCOL_AVAILABLE = bool(_MODELCONTEXTPROTOCOL_ENDPOINT)
_MODELCONTEXTPROTOCOL_IMPORT_ERROR = None if _MODELCONTEXTPROTOCOL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mcp-spec adapter"
)


_logger = logging.getLogger("oktimas.modelcontextprotocol")


def is_modelcontextprotocol_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MODELCONTEXTPROTOCOL_AVAILABLE


def modelcontextprotocol_memory_add(text: str, namespace: str = "modelcontextprotocol") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-spec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def modelcontextprotocol_memory_search(query: str, namespace: str = "modelcontextprotocol", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-spec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def modelcontextprotocol_get_info() -> dict:
    """Return mcp-spec integration info for discovery/registry."""
    return {
        "name": "mcp-spec",
        "repo": "https://github.com/modelcontextprotocol/modelcontextprotocol",
        "license": "unverified",
        "kind": "adapter",
        "available": _MODELCONTEXTPROTOCOL_AVAILABLE,
        "load_error": _MODELCONTEXTPROTOCOL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_modelcontextprotocol_available",
            "modelcontextprotocol_memory_add",
            "modelcontextprotocol_memory_search",
        ],
    }


__all__ = [
    "is_modelcontextprotocol_available",
    "modelcontextprotocol_memory_add",
    "modelcontextprotocol_memory_search",
    "modelcontextprotocol_get_info",
]

if _MODELCONTEXTPROTOCOL_AVAILABLE:
    _logger.info("mcp-spec adapter configured")
else:
    _logger.debug("mcp-spec adapter not configured")
