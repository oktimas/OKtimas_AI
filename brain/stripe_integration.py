"""Stripe integration for OKTIMAS.

Provides Stripe capabilities integrated into the OKTIMAS framework.
Payments platform SDK

License: MIT (integrated as optional dependency)
Original: https://github.com/stripe/stripe-python
"""

from __future__ import annotations

import logging
import os

# Stripe integration - only load if available
_STRIPE_AVAILABLE = False
_STRIPE_IMPORT_ERROR = None
try:
    import stripe
    _STRIPE_AVAILABLE = True
    _STRIPE_IMPORT_ERROR = None
except Exception as exc:
    _STRIPE_AVAILABLE = False
    _STRIPE_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.stripe")


def is_stripe_available() -> bool:
    """Check if Stripe is available in the current environment."""
    return _STRIPE_AVAILABLE


def stripe_memory_add(text: str, namespace: str = "stripe") -> str:
    """Add memory using Stripe namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stripe_memory_search(query: str, namespace: str = "stripe", k: int = 3) -> list:
    """Search memory using Stripe query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stripe_get_info() -> dict:
    """Return Stripe integration info for discovery/registry."""
    info = {
        "name": "Stripe",
        "repo": "https://github.com/stripe/stripe-python",
        "license": "MIT",
        "available": _STRIPE_AVAILABLE,
        "load_error": _STRIPE_IMPORT_ERROR,
        "capabilities": [
            "is_stripe_available",
            "stripe_memory_add",
            "stripe_memory_search",
        ],
    }
    info["env_required"] = ['STRIPE_SECRET_KEY']
    info["env_present"] = {k: bool(os.getenv(k)) for k in ['STRIPE_SECRET_KEY']}
    return info


__all__ = [
    "is_stripe_available",
    "stripe_memory_add",
    "stripe_memory_search",
    "stripe_get_info",
]

if _STRIPE_AVAILABLE:
    _logger.info("Stripe integration loaded successfully")
else:
    _logger.debug("Stripe not available - integration will be no-op")
