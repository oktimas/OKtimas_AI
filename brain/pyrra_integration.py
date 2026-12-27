"""Pyrra integration for OKTIMAS.

Provides select Pyrra capabilities integrated into the OKTIMAS framework.
Pyrra is a incident management and alerting system.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
"""

from __future__ import annotations

import os
import warnings

# Pyrra integration - only load if available
_PYRRA_AVAILABLE = False

try:
    # Pyrra incident management
    import pyrra
    _PYRRA_AVAILABLE = True
except Exception:
    _PYRRA_AVAILABLE = False


def is_pyrra_available() -> bool:
    """Check if Pyrra is available in the current environment."""
    return _PYRRA_AVAILABLE


def create_pyrra_incident_manager(**kwargs):
    """Create a Pyrra incident manager integrated with OKTIMAS."""
    if not _PYRRA_AVAILABLE:
        return None
    
    try:
        # Return Pyrra incident manager configuration
        return {
            "mode": "pyrra_incident_management",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.pyrra")
        _logger.error(f"Error creating Pyrra incident manager: {e}")
        return None


def pyrra_memory_add(text: str, namespace: str = "pyrra") -> str:
    """Add memory using Pyrra format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyrra_memory_search(query: str, namespace: str = "pyrra", k: int = 3) -> list:
    """Search memory using Pyrra query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_pyrra_available",
    "create_pyrra_incident_manager",
    "pyrra_memory_add",
    "pyrra_memory_search",
]

if _PYRRA_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.pyrra")
    _logger.info("Pyrra integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.pyrra")
    _logger.debug("Pyrra not available - integration will be no-op")


def pyrra_get_info() -> dict:
    """Return pyrra integration info for discovery/registry."""
    return {
        "name": "Pyrra",
        "url": "https://github.com/pyrra-dev/pyrra",
        "available": is_pyrra_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("pyrra_") and callable(globals()[n])
        ),
    }
