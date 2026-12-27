"""Sentry integration for OKTIMAS.

Provides select Sentry capabilities integrated into the OKTIMAS framework.
Sentry is an error tracking and performance monitoring platform.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# Sentry integration - only load if available
_SENTRY_AVAILABLE = False

try:
    # Sentry SDK
    import sentry_sdk
    from sentry_sdk.integrations.flask import FlaskIntegration
    from sentry_sdk.integrations.django import DjangoIntegration
    _SENTRY_AVAILABLE = True
except Exception:
    _SENTRY_AVAILABLE = False


def is_sentry_available() -> bool:
    """Check if Sentry is available in the current environment."""
    return _SENTRY_AVAILABLE


def init_sentry(dsn: str, **kwargs):
    """Initialize Sentry error tracking integrated with OKTIMAS."""
    if not _SENTRY_AVAILABLE:
        return None
    
    try:
        sentry_sdk.init(dsn=dsn, integrations=[FlaskIntegration(), DjangoIntegration()], **kwargs)
        
        return {
            "mode": "sentry_initialized",
            "dsn": dsn,
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.sentry")
        _logger.error(f"Error initializing Sentry: {e}")
        return None


def sentry_memory_add(text: str, namespace: str = "sentry") -> str:
    """Add memory using Sentry format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sentry_memory_search(query: str, namespace: str = "sentry", k: int = 3) -> list:
    """Search memory using Sentry query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_sentry_available",
    "init_sentry",
    "sentry_memory_add",
    "sentry_memory_search",
]

if _SENTRY_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.sentry")
    _logger.info("Sentry integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.sentry")
    _logger.debug("Sentry not available - integration will be no-op")


def sentry_get_info() -> dict:
    """Return sentry integration info for discovery/registry."""
    return {
        "name": "Sentry",
        "url": "https://github.com/getsentry/sentry",
        "available": is_sentry_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("sentry_") and callable(globals()[n])
        ),
    }
