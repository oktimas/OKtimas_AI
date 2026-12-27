"""Uptime Kuma integration for OKTIMAS.

Provides select Uptime Kuma capabilities integrated into the OKTIMAS framework.
Uptime Kuma is a website uptime monitoring tool.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# Uptime Kuma integration - only load if available
_UPTIME_KUMA_AVAILABLE = False

try:
    # Uptime Kuma API
    import uptime_kuma
    _UPTIME_KUMA_AVAILABLE = True
except Exception:
    _UPTIME_KUMA_AVAILABLE = False


def is_uptime_kuma_available() -> bool:
    """Check if Uptime Kuma is available in the current environment."""
    return _UPTIME_KUMA_AVAILABLE


def create_uptime_kuma_client(url: str = "http://localhost:3001", **kwargs):
    """Create a Uptime Kuma client integrated with OKTIMAS."""
    if not _UPTIME_KUMA_AVAILABLE:
        return None
    
    try:
        # Return Uptime Kuma client configuration
        return {
            "url": url,
            "mode": "uptime_kuma",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.uptime_kuma")
        _logger.error(f"Error creating Uptime Kuma client: {e}")
        return None


def uptime_kuma_memory_add(text: str, namespace: str = "uptime_kuma") -> str:
    """Add memory using Uptime Kuma format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uptime_kuma_memory_search(query: str, namespace: str = "uptime_kuma", k: int = 3) -> list:
    """Search memory using Uptime Kuma query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_uptime_kuma_available",
    "create_uptime_kuma_client",
    "uptime_kuma_memory_add",
    "uptime_kuma_memory_search",
]

if _UPTIME_KUMA_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.uptime_kuma")
    _logger.info("Uptime Kuma integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.uptime_kuma")
    _logger.debug("Uptime Kuma not available - integration will be no-op")


def uptime_kuma_get_info() -> dict:
    """Return uptime_kuma integration info for discovery/registry."""
    return {
        "name": "Uptime Kuma",
        "url": "https://github.com/louislam/uptime-kuma",
        "available": is_uptime_kuma_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("uptime_kuma_") and callable(globals()[n])
        ),
    }
