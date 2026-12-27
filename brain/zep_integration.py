"""Zep integration for OKTIMAS.

Provides select Zep capabilities integrated into the OKTIMAS framework.
Zep is a memory layer for AI applications with persistent memory.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# Zep integration - only load if available
_ZEP_AVAILABLE = False

try:
    # Zep client
    import zep_client
    _ZEP_AVAILABLE = True
except Exception:
    try:
        from zep_sdk import ZepClient
        _ZEP_AVAILABLE = True
    except Exception:
        _ZEP_AVAILABLE = False


def is_zep_available() -> bool:
    """Check if Zep is available in the current environment."""
    return _ZEP_AVAILABLE


def create_zep_client(url: str = "http://localhost:8000", **kwargs):
    """Create a Zep client integrated with OKTIMAS."""
    if not _ZEP_AVAILABLE:
        return None
    
    try:
        client = ZepClient(url=url, **kwargs)
        
        return {
            "client": client,
            "mode": "zep_memory",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.zep")
        _logger.error(f"Error creating Zep client: {e}")
        return None


def zep_memory_add(text: str, namespace: str = "zep") -> str:
    """Add memory using Zep format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zep_memory_search(query: str, namespace: str = "zep", k: int = 3) -> list:
    """Search memory using Zep query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_zep_available",
    "create_zep_client",
    "zep_memory_add",
    "zep_memory_search",
]

if _ZEP_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.zep")
    _logger.info("Zep integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.zep")
    _logger.debug("Zep not available - integration will be no-op")


def zep_get_info() -> dict:
    """Return zep integration info for discovery/registry."""
    return {
        "name": "Zep",
        "url": "https://github.com/getzep/zep",
        "available": is_zep_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("zep_") and callable(globals()[n])
        ),
    }
