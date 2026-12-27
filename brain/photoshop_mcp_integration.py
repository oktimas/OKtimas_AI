"""photoshop-mcp integration for OKTIMAS.

photoshop-mcp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alisaitteke/photoshop-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PHOTOSHOP_MCP_URL',)
_PHOTOSHOP_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PHOTOSHOP_MCP_ENDPOINT = _val
        break
_PHOTOSHOP_MCP_AVAILABLE = bool(_PHOTOSHOP_MCP_ENDPOINT)
_PHOTOSHOP_MCP_IMPORT_ERROR = None if _PHOTOSHOP_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the photoshop-mcp adapter"
)


_logger = logging.getLogger("oktimas.photoshop_mcp")


def is_photoshop_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PHOTOSHOP_MCP_AVAILABLE


def photoshop_mcp_memory_add(text: str, namespace: str = "photoshop_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the photoshop-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def photoshop_mcp_memory_search(query: str, namespace: str = "photoshop_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for photoshop-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def photoshop_mcp_get_info() -> dict:
    """Return photoshop-mcp integration info for discovery/registry."""
    return {
        "name": "photoshop-mcp",
        "repo": "https://github.com/alisaitteke/photoshop-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _PHOTOSHOP_MCP_AVAILABLE,
        "load_error": _PHOTOSHOP_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_photoshop_mcp_available",
            "photoshop_mcp_memory_add",
            "photoshop_mcp_memory_search",
        ],
    }


__all__ = [
    "is_photoshop_mcp_available",
    "photoshop_mcp_memory_add",
    "photoshop_mcp_memory_search",
    "photoshop_mcp_get_info",
]

if _PHOTOSHOP_MCP_AVAILABLE:
    _logger.info("photoshop-mcp adapter configured")
else:
    _logger.debug("photoshop-mcp adapter not configured")
