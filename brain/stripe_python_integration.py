"""stripe-py integration for OKTIMAS.

stripe-py (MIT License) [1556] — optional Python package bridge with OKTIMAS memory.
https://github.com/stripe/stripe-python

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_STRIPE_PYTHON_AVAILABLE = False
_STRIPE_PYTHON_IMPORT_ERROR = None
try:
    import stripe  # type: ignore
    _STRIPE_PYTHON_AVAILABLE = True
    _STRIPE_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _STRIPE_PYTHON_AVAILABLE = False
    _STRIPE_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.stripe_python")
_ENV_REQUIRED = ()


def is_stripe_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _STRIPE_PYTHON_AVAILABLE


def stripe_python_memory_add(text: str, namespace: str = "stripe_python") -> str:
    """Store a note in the OKTIMAS memory layer under the stripe-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stripe_python_memory_search(query: str, namespace: str = "stripe_python", k: int = 3) -> list:
    """Search OKTIMAS memory for stripe-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stripe_python_get_info() -> dict:
    """Return stripe-py integration info for discovery/registry."""
    info = {
        "name": "stripe-py",
        "repo": "https://github.com/stripe/stripe-python",
        "license": "MIT License",
        "package": "stripe",
        "available": _STRIPE_PYTHON_AVAILABLE,
        "load_error": _STRIPE_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_stripe_python_available",
            "stripe_python_memory_add",
            "stripe_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_stripe_python_available",
    "stripe_python_memory_add",
    "stripe_python_memory_search",
    "stripe_python_get_info",
]

if _STRIPE_PYTHON_AVAILABLE:
    _logger.info("stripe-py integration loaded")
else:
    _logger.debug("stripe-py not available - no-op bridge")
