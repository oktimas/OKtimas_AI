"""Jaeger integration for OKTIMAS.

Provides select Jaeger capabilities integrated into the OKTIMAS framework.
Jaeger is a distributed tracing system inspired by Dapper and OpenTelemetry.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
"""

from __future__ import annotations

import os
import warnings

# Jaeger integration - only load if available
_JAEGER_AVAILABLE = False

try:
    # Jaeger client
    from jaeger_client import Config
    _JAEGER_AVAILABLE = True
except Exception:
    try:
        import jaeger_client
        _JAEGER_AVAILABLE = True
    except Exception:
        _JAEGER_AVAILABLE = False


def is_jaeger_available() -> bool:
    """Check if Jaeger is available in the current environment."""
    return _JAEGER_AVAILABLE


def create_jaeger_tracer(host: str = "localhost", port: int = 6831, **kwargs):
    """Create a Jaeger tracer integrated with OKTIMAS."""
    if not _JAEGER_AVAILABLE:
        return None
    
    try:
        config = Config(
            config={},
            service_name='oktimas',
            validate=True,
            server_handlers=None,
            **kwargs
        )
        
        tracer = config.initialize_tracer()
        
        return {
            "tracer": tracer,
            "mode": "jaeger_tracing",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.jaeger")
        _logger.error(f"Error creating Jaeger tracer: {e}")
        return None


def jaeger_memory_add(text: str, namespace: str = "jaeger") -> str:
    """Add memory using Jaeger format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jaeger_memory_search(query: str, namespace: str = "jaeger", k: int = 3) -> list:
    """Search memory using Jaeger query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_jaeger_available",
    "create_jaeger_tracer",
    "jaeger_memory_add",
    "jaeger_memory_search",
]

if _JAEGER_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.jaeger")
    _logger.info("Jaeger integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.jaeger")
    _logger.debug("Jaeger not available - integration will be no-op")


def jaeger_get_info() -> dict:
    """Return jaeger integration info for discovery/registry."""
    return {
        "name": "Jaeger",
        "url": "https://github.com/jaegertracing/jaeger",
        "available": is_jaeger_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("jaeger_") and callable(globals()[n])
        ),
    }
