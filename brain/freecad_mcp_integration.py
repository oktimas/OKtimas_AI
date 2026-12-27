"""neka-nat/freecad-mcp integration for OKTIMAS.

neka-nat/freecad-mcp (MIT) [1312] — optional Python package bridge with OKTIMAS memory.
https://github.com/neka-nat/freecad-mcp

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FREECAD_MCP_AVAILABLE = False
_FREECAD_MCP_IMPORT_ERROR = None
try:
    import freecad_mcp  # type: ignore
    _FREECAD_MCP_AVAILABLE = True
    _FREECAD_MCP_IMPORT_ERROR = None
except BaseException as exc:
    _FREECAD_MCP_AVAILABLE = False
    _FREECAD_MCP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.freecad_mcp")
_ENV_REQUIRED = ()


def is_freecad_mcp_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FREECAD_MCP_AVAILABLE


def freecad_mcp_memory_add(text: str, namespace: str = "freecad_mcp") -> str:
    """Store a note in the OKTIMAS memory layer under the neka-nat/freecad-mcp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def freecad_mcp_memory_search(query: str, namespace: str = "freecad_mcp", k: int = 3) -> list:
    """Search OKTIMAS memory for neka-nat/freecad-mcp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def freecad_mcp_get_info() -> dict:
    """Return neka-nat/freecad-mcp integration info for discovery/registry."""
    info = {
        "name": "neka-nat/freecad-mcp",
        "repo": "https://github.com/neka-nat/freecad-mcp",
        "license": "MIT",
        "package": "freecad-mcp",
        "available": _FREECAD_MCP_AVAILABLE,
        "load_error": _FREECAD_MCP_IMPORT_ERROR,
        "capabilities": [
            "is_freecad_mcp_available",
            "freecad_mcp_memory_add",
            "freecad_mcp_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_freecad_mcp_available",
    "freecad_mcp_memory_add",
    "freecad_mcp_memory_search",
    "freecad_mcp_get_info",
]

if _FREECAD_MCP_AVAILABLE:
    _logger.info("neka-nat/freecad-mcp integration loaded")
else:
    _logger.debug("neka-nat/freecad-mcp not available - no-op bridge")
