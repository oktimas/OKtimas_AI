"""phone-harness integration for OKTIMAS.

phone-harness (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/phone-harness/phone-harness

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PHONE_HARNESS_URL',)
_PHONE_HARNESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PHONE_HARNESS_ENDPOINT = _val
        break
_PHONE_HARNESS_AVAILABLE = bool(_PHONE_HARNESS_ENDPOINT)
_PHONE_HARNESS_IMPORT_ERROR = None if _PHONE_HARNESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the phone-harness adapter"
)


_logger = logging.getLogger("oktimas.phone_harness")


def is_phone_harness_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PHONE_HARNESS_AVAILABLE


def phone_harness_memory_add(text: str, namespace: str = "phone_harness") -> str:
    """Store a note in the OKTIMAS memory layer under the phone-harness namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def phone_harness_memory_search(query: str, namespace: str = "phone_harness", k: int = 3) -> list:
    """Search OKTIMAS memory for phone-harness notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def phone_harness_get_info() -> dict:
    """Return phone-harness integration info for discovery/registry."""
    return {
        "name": "phone-harness",
        "repo": "https://github.com/phone-harness/phone-harness",
        "license": "unverified",
        "kind": "adapter",
        "available": _PHONE_HARNESS_AVAILABLE,
        "load_error": _PHONE_HARNESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_phone_harness_available",
            "phone_harness_memory_add",
            "phone_harness_memory_search",
        ],
    }


__all__ = [
    "is_phone_harness_available",
    "phone_harness_memory_add",
    "phone_harness_memory_search",
    "phone_harness_get_info",
]

if _PHONE_HARNESS_AVAILABLE:
    _logger.info("phone-harness adapter configured")
else:
    _logger.debug("phone-harness adapter not configured")
