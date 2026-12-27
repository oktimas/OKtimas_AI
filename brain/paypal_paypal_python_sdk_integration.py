"""paypal/PayPal-Python-SDK integration for OKTIMAS.

paypal/PayPal-Python-SDK (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/paypal/PayPal-Python-SDK

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PAYPAL_PAYPAL_PYTHON_SDK_URL',)
_PAYPAL_PAYPAL_PYTHON_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PAYPAL_PAYPAL_PYTHON_SDK_ENDPOINT = _val
        break
_PAYPAL_PAYPAL_PYTHON_SDK_AVAILABLE = bool(_PAYPAL_PAYPAL_PYTHON_SDK_ENDPOINT)
_PAYPAL_PAYPAL_PYTHON_SDK_IMPORT_ERROR = None if _PAYPAL_PAYPAL_PYTHON_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the paypal/PayPal-Python-SDK adapter"
)


_logger = logging.getLogger("oktimas.paypal_paypal_python_sdk")


def is_paypal_paypal_python_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PAYPAL_PAYPAL_PYTHON_SDK_AVAILABLE


def paypal_paypal_python_sdk_memory_add(text: str, namespace: str = "paypal_paypal_python_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the paypal/PayPal-Python-SDK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paypal_paypal_python_sdk_memory_search(query: str, namespace: str = "paypal_paypal_python_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for paypal/PayPal-Python-SDK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paypal_paypal_python_sdk_get_info() -> dict:
    """Return paypal/PayPal-Python-SDK integration info for discovery/registry."""
    return {
        "name": "paypal/PayPal-Python-SDK",
        "repo": "https://github.com/paypal/PayPal-Python-SDK",
        "license": "unverified",
        "kind": "adapter",
        "available": _PAYPAL_PAYPAL_PYTHON_SDK_AVAILABLE,
        "load_error": _PAYPAL_PAYPAL_PYTHON_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_paypal_paypal_python_sdk_available",
            "paypal_paypal_python_sdk_memory_add",
            "paypal_paypal_python_sdk_memory_search",
        ],
    }


__all__ = [
    "is_paypal_paypal_python_sdk_available",
    "paypal_paypal_python_sdk_memory_add",
    "paypal_paypal_python_sdk_memory_search",
    "paypal_paypal_python_sdk_get_info",
]

if _PAYPAL_PAYPAL_PYTHON_SDK_AVAILABLE:
    _logger.info("paypal/PayPal-Python-SDK adapter configured")
else:
    _logger.debug("paypal/PayPal-Python-SDK adapter not configured")
