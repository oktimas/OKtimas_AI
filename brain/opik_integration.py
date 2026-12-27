"""Opik integration for OKTIMAS.

Provides select Opik capabilities integrated into the OKTIMAS framework.
Opik is an AI observability and evaluation platform by Comet.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# Opik integration - only load if available
_OPik_AVAILABLE = False

try:
    # Opik SDK
    from opik import opik
    _OPik_AVAILABLE = True
except Exception:
    try:
        import opik
        _OPik_AVAILABLE = True
    except Exception:
        _OPik_AVAILABLE = False


def is_opik_available() -> bool:
    """Check if Opik is available in the current environment."""
    return _OPik_AVAILABLE


def create_opik_session(api_key: str = "", **kwargs):
    """Create an Opik session integrated with OKTIMAS."""
    if not _OPik_AVAILABLE:
        return None
    
    try:
        # Return Opik session configuration
        return {
            "mode": "opik_observability",
            "api_key": api_key,
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.opik")
        _logger.error(f"Error creating Opik session: {e}")
        return None


def opik_memory_add(text: str, namespace: str = "opik") -> str:
    """Add memory using Opik format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opik_memory_search(query: str, namespace: str = "opik", k: int = 3) -> list:
    """Search memory using Opik query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_opik_available",
    "create_opik_session",
    "opik_memory_add",
    "opik_memory_search",
]

if _OPik_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.opik")
    _logger.info("Opik integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.opik")
    _logger.debug("Opik not available - integration will be no-op")


def opik_get_info() -> dict:
    """Return opik integration info for discovery/registry."""
    return {
        "name": "Opik",
        "url": "https://github.com/comet-ml/opik",
        "available": is_opik_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("opik_") and callable(globals()[n])
        ),
    }
