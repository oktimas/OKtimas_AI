"""Alertmanager integration for OKTIMAS.

Provides select Alertmanager capabilities integrated into the OKTIMAS framework.
Alertmanager handles alert routing and silencing for Prometheus.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
"""

from __future__ import annotations

import os
import warnings

# Alertmanager integration - only load if available
_ALERTMANAGER_AVAILABLE = False

try:
    # Alertmanager client
    from alertmanager_client import AlertmanagerClient
    _ALERTMANAGER_AVAILABLE = True
except Exception:
    try:
        import alertmanager
        _ALERTMANAGER_AVAILABLE = True
    except Exception:
        _ALERTMANAGER_AVAILABLE = False


def is_alertmanager_available() -> bool:
    """Check if Alertmanager is available in the current environment."""
    return _ALERTMANAGER_AVAILABLE


def create_alertmanager_client(url: str, **kwargs):
    """Create an Alertmanager client integrated with OKTIMAS."""
    if not _ALERTMANAGER_AVAILABLE:
        return None
    
    try:
        client = AlertmanagerClient(url=url, **kwargs)
        
        return {
            "client": client,
            "mode": "alertmanager",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.alertmanager")
        _logger.error(f"Error creating Alertmanager client: {e}")
        return None


def alertmanager_memory_add(text: str, namespace: str = "alertmanager") -> str:
    """Add memory using Alertmanager format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def alertmanager_memory_search(query: str, namespace: str = "alertmanager", k: int = 3) -> list:
    """Search memory using Alertmanager query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_alertmanager_available",
    "create_alertmanager_client",
    "alertmanager_memory_add",
    "alertmanager_memory_search",
]

if _ALERTMANAGER_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.alertmanager")
    _logger.info("Alertmanager integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.alertmanager")
    _logger.debug("Alertmanager not available - integration will be no-op")


def alertmanager_get_info() -> dict:
    """Return alertmanager integration info for discovery/registry."""
    return {
        "name": "Alertmanager",
        "url": "https://github.com/prometheus/alertmanager",
        "available": is_alertmanager_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("alertmanager_") and callable(globals()[n])
        ),
    }
