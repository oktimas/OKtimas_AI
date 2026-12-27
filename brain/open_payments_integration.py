"""Open Payments integration for OKTIMAS.

Open Payments (unverified) [496] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/interledger/open-payments

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_PAYMENTS_URL',)
_OPEN_PAYMENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_PAYMENTS_ENDPOINT = _val
        break
_OPEN_PAYMENTS_AVAILABLE = bool(_OPEN_PAYMENTS_ENDPOINT)
_OPEN_PAYMENTS_IMPORT_ERROR = None if _OPEN_PAYMENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open Payments adapter"
)


_logger = logging.getLogger("oktimas.open_payments")


def is_open_payments_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_PAYMENTS_AVAILABLE


def open_payments_memory_add(text: str, namespace: str = "open_payments") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Payments namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_payments_memory_search(query: str, namespace: str = "open_payments", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Payments notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_payments_get_info() -> dict:
    """Return Open Payments integration info for discovery/registry."""
    return {
        "name": "Open Payments",
        "repo": "https://github.com/interledger/open-payments",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_PAYMENTS_AVAILABLE,
        "load_error": _OPEN_PAYMENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_payments_available",
            "open_payments_memory_add",
            "open_payments_memory_search",
        ],
    }


__all__ = [
    "is_open_payments_available",
    "open_payments_memory_add",
    "open_payments_memory_search",
    "open_payments_get_info",
]

if _OPEN_PAYMENTS_AVAILABLE:
    _logger.info("Open Payments adapter configured")
else:
    _logger.debug("Open Payments adapter not configured")
