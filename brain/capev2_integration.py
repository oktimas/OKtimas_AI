"""CAPEv2 integration for OKTIMAS.

CAPEv2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kevoreilly/CAPEv2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CAPEV2_URL',)
_CAPEV2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAPEV2_ENDPOINT = _val
        break
_CAPEV2_AVAILABLE = bool(_CAPEV2_ENDPOINT)
_CAPEV2_IMPORT_ERROR = None if _CAPEV2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CAPEv2 adapter"
)


_logger = logging.getLogger("oktimas.capev2")


def is_capev2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAPEV2_AVAILABLE


def capev2_memory_add(text: str, namespace: str = "capev2") -> str:
    """Store a note in the OKTIMAS memory layer under the CAPEv2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def capev2_memory_search(query: str, namespace: str = "capev2", k: int = 3) -> list:
    """Search OKTIMAS memory for CAPEv2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def capev2_get_info() -> dict:
    """Return CAPEv2 integration info for discovery/registry."""
    return {
        "name": "CAPEv2",
        "repo": "https://github.com/kevoreilly/CAPEv2",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAPEV2_AVAILABLE,
        "load_error": _CAPEV2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_capev2_available",
            "capev2_memory_add",
            "capev2_memory_search",
        ],
    }


__all__ = [
    "is_capev2_available",
    "capev2_memory_add",
    "capev2_memory_search",
    "capev2_get_info",
]

if _CAPEV2_AVAILABLE:
    _logger.info("CAPEv2 adapter configured")
else:
    _logger.debug("CAPEv2 adapter not configured")
