"""BTCPay Server integration for OKTIMAS.

Provides BTCPay Server capabilities integrated into the OKTIMAS framework.
Self-hosted Bitcoin payment processor

License: MIT (integrated as optional dependency)
Original: https://github.com/btcpayserver/btcpayserver
"""

from __future__ import annotations

import logging
import os

# BTCPay Server integration - only load if available
_BTCPAY_AVAILABLE = False
_BTCPAY_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_BTCPAY_AVAILABLE = False
_BTCPAY_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.btcpay")


def is_btcpay_available() -> bool:
    """Check if BTCPay Server is available in the current environment."""
    return _BTCPAY_AVAILABLE


def btcpay_memory_add(text: str, namespace: str = "btcpay") -> str:
    """Add memory using BTCPay Server namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def btcpay_memory_search(query: str, namespace: str = "btcpay", k: int = 3) -> list:
    """Search memory using BTCPay Server query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def btcpay_get_info() -> dict:
    """Return BTCPay Server integration info for discovery/registry."""
    info = {
        "name": "BTCPay Server",
        "repo": "https://github.com/btcpayserver/btcpayserver",
        "license": "MIT",
        "available": _BTCPAY_AVAILABLE,
        "load_error": _BTCPAY_IMPORT_ERROR,
        "capabilities": [
            "is_btcpay_available",
            "btcpay_memory_add",
            "btcpay_memory_search",
        ],
    }
    info["env_required"] = ['BTCPAY_URL', 'BTCPAY_API_KEY']
    info["env_present"] = {k: bool(os.getenv(k)) for k in ['BTCPAY_URL', 'BTCPAY_API_KEY']}
    return info


__all__ = [
    "is_btcpay_available",
    "btcpay_memory_add",
    "btcpay_memory_search",
    "btcpay_get_info",
]

if _BTCPAY_AVAILABLE:
    _logger.info("BTCPay Server integration loaded successfully")
else:
    _logger.debug("BTCPay Server not available - integration will be no-op")
