"""stripe-go integration for OKTIMAS.

stripe-go (unverified) [639] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stripe/stripe-go

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_STRIPE_GO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STRIPE_GO_ENDPOINT = _val
        break
_STRIPE_GO_AVAILABLE = bool(_STRIPE_GO_ENDPOINT)
_STRIPE_GO_IMPORT_ERROR = None if _STRIPE_GO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the stripe-go adapter"
)


_logger = logging.getLogger("oktimas.stripe_go")


def is_stripe_go_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STRIPE_GO_AVAILABLE


def stripe_go_memory_add(text: str, namespace: str = "stripe_go") -> str:
    """Store a note in the OKTIMAS memory layer under the stripe-go namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stripe_go_memory_search(query: str, namespace: str = "stripe_go", k: int = 3) -> list:
    """Search OKTIMAS memory for stripe-go notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stripe_go_get_info() -> dict:
    """Return stripe-go integration info for discovery/registry."""
    return {
        "name": "stripe-go",
        "repo": "https://github.com/stripe/stripe-go",
        "license": "unverified",
        "kind": "adapter",
        "available": _STRIPE_GO_AVAILABLE,
        "load_error": _STRIPE_GO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stripe_go_available",
            "stripe_go_memory_add",
            "stripe_go_memory_search",
        ],
    }


__all__ = [
    "is_stripe_go_available",
    "stripe_go_memory_add",
    "stripe_go_memory_search",
    "stripe_go_get_info",
]

if _STRIPE_GO_AVAILABLE:
    _logger.info("stripe-go adapter configured")
else:
    _logger.debug("stripe-go adapter not configured")
