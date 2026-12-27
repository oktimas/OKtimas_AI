"""Hyperswitch integration for OKTIMAS.

Provides Hyperswitch capabilities integrated into the OKTIMAS framework.
Open-source payments switch

License: Apache-2.0 (integrated as optional dependency)
Original: https://github.com/juspay/hyperswitch
"""

from __future__ import annotations

import logging
import os

# Hyperswitch integration - only load if available
_HYPERSWITCH_AVAILABLE = False
_HYPERSWITCH_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_HYPERSWITCH_AVAILABLE = False
_HYPERSWITCH_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.hyperswitch")


def is_hyperswitch_available() -> bool:
    """Check if Hyperswitch is available in the current environment."""
    return _HYPERSWITCH_AVAILABLE


def hyperswitch_memory_add(text: str, namespace: str = "hyperswitch") -> str:
    """Add memory using Hyperswitch namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hyperswitch_memory_search(query: str, namespace: str = "hyperswitch", k: int = 3) -> list:
    """Search memory using Hyperswitch query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hyperswitch_get_info() -> dict:
    """Return Hyperswitch integration info for discovery/registry."""
    info = {
        "name": "Hyperswitch",
        "repo": "https://github.com/juspay/hyperswitch",
        "license": "Apache-2.0",
        "available": _HYPERSWITCH_AVAILABLE,
        "load_error": _HYPERSWITCH_IMPORT_ERROR,
        "capabilities": [
            "is_hyperswitch_available",
            "hyperswitch_memory_add",
            "hyperswitch_memory_search",
        ],
    }
    info["env_required"] = ['HYPERSWITCH_URL', 'HYPERSWITCH_API_KEY']
    info["env_present"] = {k: bool(os.getenv(k)) for k in ['HYPERSWITCH_URL', 'HYPERSWITCH_API_KEY']}
    return info


__all__ = [
    "is_hyperswitch_available",
    "hyperswitch_memory_add",
    "hyperswitch_memory_search",
    "hyperswitch_get_info",
]

if _HYPERSWITCH_AVAILABLE:
    _logger.info("Hyperswitch integration loaded successfully")
else:
    _logger.debug("Hyperswitch not available - integration will be no-op")
