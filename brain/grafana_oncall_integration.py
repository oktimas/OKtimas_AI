"""Grafana OnCall integration for OKTIMAS.

Provides select Grafana OnCall capabilities integrated into the OKTIMAS framework.
Grafana OnCall is an incident management and on-call scheduling tool.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
"""

from __future__ import annotations

import os
import warnings

# Grafana OnCall integration - only load if available
_GRAFANA_ONCALL_AVAILABLE = False

try:
    # Grafana OnCall client
    from Grafana.OnCall import OnCallClient
    _GRAFANA_ONCALL_AVAILABLE = True
except Exception:
    try:
        from grafana_oncall import OnCallClient
        _GRAFANA_ONCALL_AVAILABLE = True
    except Exception:
        _GRAFANA_ONCALL_AVAILABLE = False


def is_grafana_oncall_available() -> bool:
    """Check if Grafana OnCall is available in the current environment."""
    return _GRAFANA_ONCALL_AVAILABLE


def create_grafana_oncall_client(url: str, **kwargs):
    """Create a Grafana OnCall client integrated with OKTIMAS."""
    if not _GRAFANA_ONCALL_AVAILABLE:
        return None
    
    try:
        client = OnCallClient(url=url, **kwargs)
        
        return {
            "client": client,
            "mode": "grafana_oncall",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.grafana_oncall")
        _logger.error(f"Error creating Grafana OnCall client: {e}")
        return None


def grafana_oncall_memory_add(text: str, namespace: str = "grafana_oncall") -> str:
    """Add memory using Grafana OnCall format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grafana_oncall_memory_search(query: str, namespace: str = "grafana_oncall", k: int = 3) -> list:
    """Search memory using Grafana OnCall query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_grafana_oncall_available",
    "create_grafana_oncall_client",
    "grafana_oncall_memory_add",
    "grafana_oncall_memory_search",
]

if _GRAFANA_ONCALL_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.grafana_oncall")
    _logger.info("Grafana OnCall integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.grafana_oncall")
    _logger.debug("Grafana OnCall not available - integration will be no-op")


def grafana_oncall_get_info() -> dict:
    """Return grafana_oncall integration info for discovery/registry."""
    return {
        "name": "Grafana Oncall",
        "url": "https://github.com/grafana/oncall",
        "available": is_grafana_oncall_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("grafana_oncall_") and callable(globals()[n])
        ),
    }
