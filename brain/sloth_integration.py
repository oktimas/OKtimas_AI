"""Sloth integration for OKTIMAS.

Provides select Sloth capabilities integrated into the OKTIMAS framework.
Sloth is a Python library for lazy evaluation and memoization.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# Sloth integration - only load if available
_SLOTH_AVAILABLE = False

try:
    # Sloth library
    import sloth
    _SLOTH_AVAILABLE = True
except Exception:
    _SLOTH_AVAILABLE = False


def is_sloth_available() -> bool:
    """Check if Sloth is available in the current environment."""
    return _SLOTH_AVAILABLE


def create_sloth_memoizer(**kwargs):
    """Create a Sloth memoizer integrated with OKTIMAS."""
    if not _SLOTH_AVAILABLE:
        return None
    
    try:
        # Return Sloth memoizer configuration
        return {
            "mode": "sloth_memoization",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.sloth")
        _logger.error(f"Error creating Sloth memoizer: {e}")
        return None


def sloth_memory_add(text: str, namespace: str = "sloth") -> str:
    """Add memory using Sloth format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sloth_memory_search(query: str, namespace: str = "sloth", k: int = 3) -> list:
    """Search memory using Sloth query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_sloth_available",
    "create_sloth_memoizer",
    "sloth_memory_add",
    "sloth_memory_search",
]

if _SLOTH_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.sloth")
    _logger.info("Sloth integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.sloth")
    _logger.debug("Sloth not available - integration will be no-op")


def sloth_get_info() -> dict:
    """Return sloth integration info for discovery/registry."""
    return {
        "name": "Sloth",
        "url": "https://github.com/slok/sloth",
        "available": is_sloth_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("sloth_") and callable(globals()[n])
        ),
    }
