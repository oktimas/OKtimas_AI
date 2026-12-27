"""mcp-scan integration for OKTIMAS.

mcp-scan (unverified) [466] — optional Python package bridge with OKTIMAS memory.
https://github.com/snyk/agent-scan

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MCP_SCAN_2_AVAILABLE = False
_MCP_SCAN_2_IMPORT_ERROR = None
try:
    import mcp_scan  # type: ignore
    _MCP_SCAN_2_AVAILABLE = True
    _MCP_SCAN_2_IMPORT_ERROR = None
except BaseException as exc:
    _MCP_SCAN_2_AVAILABLE = False
    _MCP_SCAN_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mcp_scan_2")
_ENV_REQUIRED = ('MCP_SCAN_2_URL',)


def is_mcp_scan_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MCP_SCAN_2_AVAILABLE


def mcp_scan_2_memory_add(text: str, namespace: str = "mcp_scan_2") -> str:
    """Store a note in the OKTIMAS memory layer under the mcp-scan namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcp_scan_2_memory_search(query: str, namespace: str = "mcp_scan_2", k: int = 3) -> list:
    """Search OKTIMAS memory for mcp-scan notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcp_scan_2_get_info() -> dict:
    """Return mcp-scan integration info for discovery/registry."""
    info = {
        "name": "mcp-scan",
        "repo": "https://github.com/snyk/agent-scan",
        "license": "unverified",
        "package": "mcp-scan",
        "available": _MCP_SCAN_2_AVAILABLE,
        "load_error": _MCP_SCAN_2_IMPORT_ERROR,
        "capabilities": [
            "is_mcp_scan_2_available",
            "mcp_scan_2_memory_add",
            "mcp_scan_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mcp_scan_2_available",
    "mcp_scan_2_memory_add",
    "mcp_scan_2_memory_search",
    "mcp_scan_2_get_info",
]

if _MCP_SCAN_2_AVAILABLE:
    _logger.info("mcp-scan integration loaded")
else:
    _logger.debug("mcp-scan not available - no-op bridge")
