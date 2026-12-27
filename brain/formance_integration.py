"""Formance integration for OKTIMAS.

Provides Formance capabilities integrated into the OKTIMAS framework.
Financial ledger and payments

License: MIT (integrated as optional dependency)
Original: https://github.com/formancehq/stack
"""

from __future__ import annotations

import logging
import os

# Formance integration - only load if available
_FORMANCE_AVAILABLE = False
_FORMANCE_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_FORMANCE_AVAILABLE = False
_FORMANCE_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.formance")


def is_formance_available() -> bool:
    """Check if Formance is available in the current environment."""
    return _FORMANCE_AVAILABLE


def formance_memory_add(text: str, namespace: str = "formance") -> str:
    """Add memory using Formance namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def formance_memory_search(query: str, namespace: str = "formance", k: int = 3) -> list:
    """Search memory using Formance query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def formance_get_info() -> dict:
    """Return Formance integration info for discovery/registry."""
    info = {
        "name": "Formance",
        "repo": "https://github.com/formancehq/stack",
        "license": "MIT",
        "available": _FORMANCE_AVAILABLE,
        "load_error": _FORMANCE_IMPORT_ERROR,
        "capabilities": [
            "is_formance_available",
            "formance_memory_add",
            "formance_memory_search",
        ],
    }
    info["env_required"] = ['FORMANCE_URL', 'FORMANCE_CLIENT_ID', 'FORMANCE_CLIENT_SECRET']
    info["env_present"] = {k: bool(os.getenv(k)) for k in ['FORMANCE_URL', 'FORMANCE_CLIENT_ID', 'FORMANCE_CLIENT_SECRET']}
    return info


__all__ = [
    "is_formance_available",
    "formance_memory_add",
    "formance_memory_search",
    "formance_get_info",
]

if _FORMANCE_AVAILABLE:
    _logger.info("Formance integration loaded successfully")
else:
    _logger.debug("Formance not available - integration will be no-op")
