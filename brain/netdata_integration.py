"""Netdata integration for OKTIMAS.

Provides select Netdata capabilities integrated into the OKTIMAS framework.
Netdata is real-time monitoring for applications and infrastructure.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
"""

from __future__ import annotations

import os
import warnings

# Netdata integration - only load if available
_NETDATA_AVAILABLE = False

try:
    # Netdata client
    from netdata import NetdataClient
    _NETDATA_AVAILABLE = True
except Exception:
    try:
        import netdata
        _NETDATA_AVAILABLE = True
    except Exception:
        _NETDATA_AVAILABLE = False


def is_netdata_available() -> bool:
    """Check if Netdata is available in the current environment."""
    return _NETDATA_AVAILABLE


def create_netdata_client(url: str = "http://localhost:19999", **kwargs):
    """Create a Netdata client integrated with OKTIMAS."""
    if not _NETDATA_AVAILABLE:
        return None
    
    try:
        client = NetdataClient(url=url, **kwargs)
        
        return {
            "client": client,
            "mode": "netdata",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.netdata")
        _logger.error(f"Error creating Netdata client: {e}")
        return None


def netdata_memory_add(text: str, namespace: str = "netdata") -> str:
    """Add memory using Netdata format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def netdata_memory_search(query: str, namespace: str = "netdata", k: int = 3) -> list:
    """Search memory using Netdata query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_netdata_available",
    "create_netdata_client",
    "netdata_memory_add",
    "netdata_memory_search",
]

if _NETDATA_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.netdata")
    _logger.info("Netdata integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.netdata")
    _logger.debug("Netdata not available - integration will be no-op")


def netdata_get_info() -> dict:
    """Return netdata integration info for discovery/registry."""
    return {
        "name": "Netdata",
        "url": "https://github.com/netdata/netdata",
        "available": is_netdata_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("netdata_") and callable(globals()[n])
        ),
    }
