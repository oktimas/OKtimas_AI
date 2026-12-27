"""Jasmin SMS Gateway integration for OKTIMAS.

Jasmin SMS Gateway (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jookies/jasmin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JASMIN_SMS_GATEWAY_URL',)
_JASMIN_SMS_GATEWAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JASMIN_SMS_GATEWAY_ENDPOINT = _val
        break
_JASMIN_SMS_GATEWAY_AVAILABLE = bool(_JASMIN_SMS_GATEWAY_ENDPOINT)
_JASMIN_SMS_GATEWAY_IMPORT_ERROR = None if _JASMIN_SMS_GATEWAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Jasmin SMS Gateway adapter"
)


_logger = logging.getLogger("oktimas.jasmin_sms_gateway")


def is_jasmin_sms_gateway_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JASMIN_SMS_GATEWAY_AVAILABLE


def jasmin_sms_gateway_memory_add(text: str, namespace: str = "jasmin_sms_gateway") -> str:
    """Store a note in the OKTIMAS memory layer under the Jasmin SMS Gateway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jasmin_sms_gateway_memory_search(query: str, namespace: str = "jasmin_sms_gateway", k: int = 3) -> list:
    """Search OKTIMAS memory for Jasmin SMS Gateway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jasmin_sms_gateway_get_info() -> dict:
    """Return Jasmin SMS Gateway integration info for discovery/registry."""
    return {
        "name": "Jasmin SMS Gateway",
        "repo": "https://github.com/jookies/jasmin",
        "license": "unverified",
        "kind": "adapter",
        "available": _JASMIN_SMS_GATEWAY_AVAILABLE,
        "load_error": _JASMIN_SMS_GATEWAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jasmin_sms_gateway_available",
            "jasmin_sms_gateway_memory_add",
            "jasmin_sms_gateway_memory_search",
        ],
    }


__all__ = [
    "is_jasmin_sms_gateway_available",
    "jasmin_sms_gateway_memory_add",
    "jasmin_sms_gateway_memory_search",
    "jasmin_sms_gateway_get_info",
]

if _JASMIN_SMS_GATEWAY_AVAILABLE:
    _logger.info("Jasmin SMS Gateway adapter configured")
else:
    _logger.debug("Jasmin SMS Gateway adapter not configured")
