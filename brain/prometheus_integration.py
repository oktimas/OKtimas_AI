"""Prometheus integration for OKTIMAS.

Provides select Prometheus capabilities integrated into the OKTIMAS framework.
Prometheus is an open-source monitoring and toolkit for time-series data.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
"""

from __future__ import annotations

import os
import warnings

# Prometheus integration - only load if available
_PROMETHEUS_AVAILABLE = False

try:
    # Prometheus client
    from prometheus_client import Counter, Gauge, start_http_server
    _PROMETHEUS_AVAILABLE = True
except Exception:
    _PROMETHEUS_AVAILABLE = False


def is_prometheus_available() -> bool:
    """Check if Prometheus is available in the current environment."""
    return _PROMETHEUS_AVAILABLE


def create_prometheus_metrics(port: int = 8000, **kwargs):
    """Create Prometheus metrics server integrated with OKTIMAS."""
    if not _PROMETHEUS_AVAILABLE:
        return None
    
    try:
        # Start Prometheus HTTP server
        start_http_server(port, **kwargs)
        
        # Create sample metrics
        REQUEST_COUNT = Counter('oktimas_requests_total', 'Total requests processed')
        MEMORY_USAGE = Gauge('oktimas_memory_usage_bytes', 'Memory usage in bytes')
        
        return {
            "mode": "prometheus_metrics",
            "port": port,
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.prometheus")
        _logger.error(f"Error creating Prometheus metrics: {e}")
        return None


def prometheus_memory_add(text: str, namespace: str = "prometheus") -> str:
    """Add memory using Prometheus format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prometheus_memory_search(query: str, namespace: str = "prometheus", k: int = 3) -> list:
    """Search memory using Prometheus query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_prometheus_available",
    "create_prometheus_metrics",
    "prometheus_memory_add",
    "prometheus_memory_search",
]

if _PROMETHEUS_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.prometheus")
    _logger.info("Prometheus integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.prometheus")
    _logger.debug("Prometheus not available - integration will be no-op")


def prometheus_get_info() -> dict:
    """Return prometheus integration info for discovery/registry."""
    return {
        "name": "Prometheus",
        "url": "https://github.com/prometheus/prometheus",
        "available": is_prometheus_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("prometheus_") and callable(globals()[n])
        ),
    }
