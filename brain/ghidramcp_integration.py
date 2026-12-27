"""GhidraMCP integration for OKTIMAS.

GhidraMCP (unverified) [613] — optional Python package bridge with OKTIMAS memory.
https://github.com/LaurieWired/GhidraMCP

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GHIDRAMCP_AVAILABLE = False
_GHIDRAMCP_IMPORT_ERROR = None
try:
    import ghidramcp  # type: ignore
    _GHIDRAMCP_AVAILABLE = True
    _GHIDRAMCP_IMPORT_ERROR = None
except BaseException as exc:
    _GHIDRAMCP_AVAILABLE = False
    _GHIDRAMCP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ghidramcp")
_ENV_REQUIRED = ('GHIDRAMCP_URL',)


def is_ghidramcp_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GHIDRAMCP_AVAILABLE


def ghidramcp_memory_add(text: str, namespace: str = "ghidramcp") -> str:
    """Store a note in the OKTIMAS memory layer under the GhidraMCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ghidramcp_memory_search(query: str, namespace: str = "ghidramcp", k: int = 3) -> list:
    """Search OKTIMAS memory for GhidraMCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ghidramcp_get_info() -> dict:
    """Return GhidraMCP integration info for discovery/registry."""
    info = {
        "name": "GhidraMCP",
        "repo": "https://github.com/LaurieWired/GhidraMCP",
        "license": "unverified",
        "package": "ghidramcp",
        "available": _GHIDRAMCP_AVAILABLE,
        "load_error": _GHIDRAMCP_IMPORT_ERROR,
        "capabilities": [
            "is_ghidramcp_available",
            "ghidramcp_memory_add",
            "ghidramcp_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ghidramcp_available",
    "ghidramcp_memory_add",
    "ghidramcp_memory_search",
    "ghidramcp_get_info",
]

if _GHIDRAMCP_AVAILABLE:
    _logger.info("GhidraMCP integration loaded")
else:
    _logger.debug("GhidraMCP not available - no-op bridge")
