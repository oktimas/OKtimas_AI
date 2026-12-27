"""MinerU integration for OKTIMAS.

Provides MinerU capabilities integrated into the OKTIMAS framework.
Document parsing PDF to markdown

License: AGPL-3.0 (integrated as optional dependency)
Original: https://github.com/opendatalab/MinerU
"""

from __future__ import annotations

import logging
import os

# MinerU integration - only load if available
_MINERU_AVAILABLE = False
_MINERU_IMPORT_ERROR = None
try:
    import mineru
    import magic_pdf
    _MINERU_AVAILABLE = True
    _MINERU_IMPORT_ERROR = None
except Exception as exc:
    _MINERU_AVAILABLE = False
    _MINERU_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.mineru")


def is_mineru_available() -> bool:
    """Check if MinerU is available in the current environment."""
    return _MINERU_AVAILABLE


def mineru_memory_add(text: str, namespace: str = "mineru") -> str:
    """Add memory using MinerU namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mineru_memory_search(query: str, namespace: str = "mineru", k: int = 3) -> list:
    """Search memory using MinerU query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mineru_get_info() -> dict:
    """Return MinerU integration info for discovery/registry."""
    info = {
        "name": "MinerU",
        "repo": "https://github.com/opendatalab/MinerU",
        "license": "AGPL-3.0",
        "available": _MINERU_AVAILABLE,
        "load_error": _MINERU_IMPORT_ERROR,
        "capabilities": [
            "is_mineru_available",
            "mineru_memory_add",
            "mineru_memory_search",
        ],
    }

    return info


__all__ = [
    "is_mineru_available",
    "mineru_memory_add",
    "mineru_memory_search",
    "mineru_get_info",
]

if _MINERU_AVAILABLE:
    _logger.info("MinerU integration loaded successfully")
else:
    _logger.debug("MinerU not available - integration will be no-op")
