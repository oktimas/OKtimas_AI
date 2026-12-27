"""Grafana integration for OKTIMAS.

Provides select Grafana capabilities integrated into the OKTIMAS framework.
Grafana is a platform for visualizing metrics, logs, and traces.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
"""

from __future__ import annotations

import os
import warnings

# Grafana integration - only load if available
_GRAFANA_AVAILABLE = False

try:
    # Grafana API client
    import grafana_api
    _GRAFANA_AVAILABLE = True
except Exception:
    try:
        from grafana_client import GrafanaClient
        _GRAFANA_AVAILABLE = True
    except Exception:
        _GRAFANA_AVAILABLE = False


def is_grafana_available() -> bool:
    """Check if Grafana is available in the current environment."""
    return _GRAFANA_AVAILABLE


def create_grafana_client(url: str, api_key: str = "", **kwargs):
    """Create a Grafana client integrated with OKTIMAS."""
    if not _GRAFANA_AVAILABLE:
        return None
    
    try:
        if api_key:
            client = GrafanaClient(url=url, api_key=api_key, **kwargs)
        else:
            client = GrafanaClient(url=url, **kwargs)
        
        return {
            "client": client,
            "mode": "grafana",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.grafana")
        _logger.error(f"Error creating Grafana client: {e}")
        return None


def grafana_memory_add(text: str, namespace: str = "grafana") -> str:
    """Add memory using Grafana format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grafana_memory_search(query: str, namespace: str = "grafana", k: int = 3) -> list:
    """Search memory using Grafana query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_grafana_available",
    "create_grafana_client",
    "grafana_memory_add",
    "grafana_memory_search",
]

if _GRAFANA_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.grafana")
    _logger.info("Grafana integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.grafana")
    _logger.debug("Grafana not available - integration will be no-op")


def grafana_get_info() -> dict:
    """Return grafana integration info for discovery/registry."""
    return {
        "name": "Grafana",
        "url": "https://github.com/grafana/grafana",
        "available": is_grafana_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("grafana_") and callable(globals()[n])
        ),
    }
