"""scvi-tools integration for OKTIMAS.

scvi-tools (unverified) [1006] — optional Python package bridge with OKTIMAS memory.
https://github.com/scverse/scvi-tools

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SCVI_TOOLS_AVAILABLE = False
_SCVI_TOOLS_IMPORT_ERROR = None
try:
    import scvi  # type: ignore
    _SCVI_TOOLS_AVAILABLE = True
    _SCVI_TOOLS_IMPORT_ERROR = None
except BaseException as exc:
    _SCVI_TOOLS_AVAILABLE = False
    _SCVI_TOOLS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.scvi_tools")
_ENV_REQUIRED = ()


def is_scvi_tools_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SCVI_TOOLS_AVAILABLE


def scvi_tools_memory_add(text: str, namespace: str = "scvi_tools") -> str:
    """Store a note in the OKTIMAS memory layer under the scvi-tools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scvi_tools_memory_search(query: str, namespace: str = "scvi_tools", k: int = 3) -> list:
    """Search OKTIMAS memory for scvi-tools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scvi_tools_get_info() -> dict:
    """Return scvi-tools integration info for discovery/registry."""
    info = {
        "name": "scvi-tools",
        "repo": "https://github.com/scverse/scvi-tools",
        "license": "unverified",
        "package": "scvi-tools",
        "available": _SCVI_TOOLS_AVAILABLE,
        "load_error": _SCVI_TOOLS_IMPORT_ERROR,
        "capabilities": [
            "is_scvi_tools_available",
            "scvi_tools_memory_add",
            "scvi_tools_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_scvi_tools_available",
    "scvi_tools_memory_add",
    "scvi_tools_memory_search",
    "scvi_tools_get_info",
]

if _SCVI_TOOLS_AVAILABLE:
    _logger.info("scvi-tools integration loaded")
else:
    _logger.debug("scvi-tools not available - no-op bridge")
