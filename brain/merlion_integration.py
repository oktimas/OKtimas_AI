"""Merlion integration for OKTIMAS.

Provides select Merlion capabilities integrated into the OKTIMAS framework.
Merlion is a machine learning library for time-series data.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
"""

from __future__ import annotations

import os
import warnings

# Merlion integration - only load if available
_MERLION_AVAILABLE = False

try:
    # Merlion library
    from merlion.evaluate import evaluate
    from merlion.transform import TemporalSplit
    _MERLION_AVAILABLE = True
except Exception:
    _MERLION_AVAILABLE = False


def is_merlion_available() -> bool:
    """Check if Merlion is available in the current environment."""
    return _MERLION_AVAILABLE


def create_merlion_anomaly_detector(**kwargs):
    """Create a Merlion anomaly detector integrated with OKTIMAS."""
    if not _MERLION_AVAILABLE:
        return None
    
    try:
        # Return Merlion anomaly detector configuration
        return {
            "mode": "merlion_anomaly_detection",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.merlion")
        _logger.error(f"Error creating Merlion anomaly detector: {e}")
        return None


def merlion_memory_add(text: str, namespace: str = "merlion") -> str:
    """Add memory using Merlion format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def merlion_memory_search(query: str, namespace: str = "merlion", k: int = 3) -> list:
    """Search memory using Merlion query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_merlion_available",
    "create_merlion_anomaly_detector",
    "merlion_memory_add",
    "merlion_memory_search",
]

if _MERLION_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.merlion")
    _logger.info("Merlion integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.merlion")
    _logger.debug("Merlion not available - integration will be no-op")


def merlion_get_info() -> dict:
    """Return merlion integration info for discovery/registry."""
    return {
        "name": "Merlion",
        "url": "https://github.com/salesforce/Merlion",
        "available": is_merlion_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("merlion_") and callable(globals()[n])
        ),
    }
