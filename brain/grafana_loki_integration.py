"""Grafana Loki integration for OKTIMAS.

Provides select Grafana Loki capabilities integrated into the OKTIMAS framework.
Grafana Loki is a log aggregation system inspired by Prometheus.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
"""

from __future__ import annotations

import os
import warnings

# Grafana Loki integration - only load if available
_GRAFANA_LOKI_AVAILABLE = False

try:
    # Grafana Loki client
    from loki_client import LokiClient
    _GRAFANA_LOKI_AVAILABLE = True
except Exception:
    try:
        import loki
        _GRAFANA_LOKI_AVAILABLE = True
    except Exception:
        _GRAFANA_LOKI_AVAILABLE = False


def is_grafana_loki_available() -> bool:
    """Check if Grafana Loki is available in the current environment."""
    return _GRAFANA_LOKI_AVAILABLE


def create_grafana_loki_client(url: str, **kwargs):
    """Create a Grafana Loki client integrated with OKTIMAS."""
    if not _GRAFANA_LOKI_AVAILABLE:
        return None
    
    try:
        client = LokiClient(url=url, **kwargs)
        
        return {
            "client": client,
            "mode": "grafana_loki",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.grafana_loki")
        _logger.error(f"Error creating Grafana Loki client: {e}")
        return None


def grafana_loki_memory_add(text: str, namespace: str = "grafana_loki") -> str:
    """Add memory using Grafana Loki format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grafana_loki_memory_search(query: str, namespace: str = "grafana_loki", k: int = 3) -> list:
    """Search memory using Grafana Loki query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_grafana_loki_available",
    "create_grafana_loki_client",
    "grafana_loki_memory_add",
    "grafana_loki_memory_search",
]

if _GRAFANA_LOKI_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.grafana_loki")
    _logger.info("Grafana Loki integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.grafana_loki")
    _logger.debug("Grafana Loki not available - integration will be no-op")


def grafana_loki_get_info() -> dict:
    """Return grafana_loki integration info for discovery/registry."""
    return {
        "name": "Grafana Loki",
        "url": "https://github.com/grafana/loki",
        "available": is_grafana_loki_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("grafana_loki_") and callable(globals()[n])
        ),
    }
