"""jjsantos01/qgis_mcp integration for OKTIMAS.

jjsantos01/qgis_mcp (unverified) [1313] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jjsantos01/qgis_mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_QGIS_MCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QGIS_MCP_ENDPOINT = _val
        break
_QGIS_MCP_AVAILABLE = bool(_QGIS_MCP_ENDPOINT)
_QGIS_MCP_IMPORT_ERROR = None if _QGIS_MCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jjsantos01/qgis_mcp adapter"
)


_logger = logging.getLogger("oktimas.qgis_mcp")


def is_qgis_mcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QGIS_MCP_AVAILABLE


def qgis_mcp_memory_add(text: str, namespace: str = "qgis_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the jjsantos01/qgis_mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qgis_mcp_memory_search(query: str, namespace: str = "qgis_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for jjsantos01/qgis_mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qgis_mcp_get_info() -> dict:
    """Return jjsantos01/qgis_mcp integration info for discovery/registry."""
    return {
        "name": "jjsantos01/qgis_mcp",
        "repo": "https://github.com/jjsantos01/qgis_mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _QGIS_MCP_AVAILABLE,
        "load_error": _QGIS_MCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qgis_mcp_available",
            "qgis_mcp_memory_add",
            "qgis_mcp_memory_search",
        ],
    }


__all__ = [
    "is_qgis_mcp_available",
    "qgis_mcp_memory_add",
    "qgis_mcp_memory_search",
    "qgis_mcp_get_info",
]

if _QGIS_MCP_AVAILABLE:
    _logger.info("jjsantos01/qgis_mcp adapter configured")
else:
    _logger.debug("jjsantos01/qgis_mcp adapter not configured")
