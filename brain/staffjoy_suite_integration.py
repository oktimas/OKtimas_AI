"""Staffjoy/suite integration for OKTIMAS.

Staffjoy/suite (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Staffjoy/suite

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STAFFJOY_SUITE_URL',)
_STAFFJOY_SUITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STAFFJOY_SUITE_ENDPOINT = _val
        break
_STAFFJOY_SUITE_AVAILABLE = bool(_STAFFJOY_SUITE_ENDPOINT)
_STAFFJOY_SUITE_IMPORT_ERROR = None if _STAFFJOY_SUITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Staffjoy/suite adapter"
)


_logger = logging.getLogger("oktimas.staffjoy_suite")


def is_staffjoy_suite_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STAFFJOY_SUITE_AVAILABLE


def staffjoy_suite_memory_add(text: str, namespace: str = "staffjoy_suite") -> str:
    """Store a note in the OKTIMAS memory layer under the Staffjoy/suite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def staffjoy_suite_memory_search(query: str, namespace: str = "staffjoy_suite", k: int = 3) -> list:
    """Search OKTIMAS memory for Staffjoy/suite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def staffjoy_suite_get_info() -> dict:
    """Return Staffjoy/suite integration info for discovery/registry."""
    return {
        "name": "Staffjoy/suite",
        "repo": "https://github.com/Staffjoy/suite",
        "license": "unverified",
        "kind": "adapter",
        "available": _STAFFJOY_SUITE_AVAILABLE,
        "load_error": _STAFFJOY_SUITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_staffjoy_suite_available",
            "staffjoy_suite_memory_add",
            "staffjoy_suite_memory_search",
        ],
    }


__all__ = [
    "is_staffjoy_suite_available",
    "staffjoy_suite_memory_add",
    "staffjoy_suite_memory_search",
    "staffjoy_suite_get_info",
]

if _STAFFJOY_SUITE_AVAILABLE:
    _logger.info("Staffjoy/suite adapter configured")
else:
    _logger.debug("Staffjoy/suite adapter not configured")
