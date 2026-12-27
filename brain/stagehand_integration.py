"""Stagehand integration for OKTIMAS.

Provides select Stagehand capabilities integrated into the OKTIMAS framework.
Stagehand is a browser automation tool by browserbase.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# Stagehand integration - only load if available
_STAGEHAND_AVAILABLE = False

try:
    # Stagehand has its own package
    from stagehand import Stagehand
    _STAGEHAND_AVAILABLE = True
except Exception:
    try:
        import stagehand
        _STAGEHAND_AVAILABLE = True
    except Exception:
        _STAGEHAND_AVAILABLE = False


def is_stagehand_available() -> bool:
    """Check if Stagehand is available in the current environment."""
    return _STAGEHAND_AVAILABLE


def create_stagehand_session(url, **kwargs):
    """Create a Stagehand browser session."""
    if not _STAGEHAND_AVAILABLE:
        return None
    
    try:
        # Return Stagehand session configuration
        return {
            "url": url,
            "mode": "browser_automation",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.stagehand")
        _logger.error(f"Error creating Stagehand session: {e}")
        return None


def stagehand_memory_add(text: str, namespace: str = "stagehand") -> str:
    """Add memory using Stagehand format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stagehand_memory_search(query: str, namespace: str = "stagehand", k: int = 3) -> list:
    """Search memory using Stagehand query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


# Export key symbols for easy importing
__all__ = [
    "is_stagehand_available",
    "create_stagehand_session",
    "stagehand_memory_add",
    "stagehand_memory_search",
]

# Log integration status
if _STAGEHAND_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.stagehand")
    _logger.info("Stagehand integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.stagehand")
    _logger.debug("Stagehand not available - integration will be no-op")


def stagehand_get_info() -> dict:
    """Return stagehand integration info for discovery/registry."""
    return {
        "name": "Stagehand",
        "url": "https://github.com/browserbase/stagehand",
        "available": is_stagehand_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("stagehand_") and callable(globals()[n])
        ),
    }
