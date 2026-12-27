"""Kamailio integration for OKTIMAS.

Kamailio (unverified) [701] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kamailio/kamailio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KAMAILIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KAMAILIO_ENDPOINT = _val
        break
_KAMAILIO_AVAILABLE = bool(_KAMAILIO_ENDPOINT)
_KAMAILIO_IMPORT_ERROR = None if _KAMAILIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kamailio adapter"
)


_logger = logging.getLogger("oktimas.kamailio")


def is_kamailio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KAMAILIO_AVAILABLE


def kamailio_memory_add(text: str, namespace: str = "kamailio") -> str:
    """Store a note in the OKTIMAS memory layer under the Kamailio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kamailio_memory_search(query: str, namespace: str = "kamailio", k: int = 3) -> list:
    """Search OKTIMAS memory for Kamailio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kamailio_get_info() -> dict:
    """Return Kamailio integration info for discovery/registry."""
    return {
        "name": "Kamailio",
        "repo": "https://github.com/kamailio/kamailio",
        "license": "unverified",
        "kind": "adapter",
        "available": _KAMAILIO_AVAILABLE,
        "load_error": _KAMAILIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kamailio_available",
            "kamailio_memory_add",
            "kamailio_memory_search",
        ],
    }


__all__ = [
    "is_kamailio_available",
    "kamailio_memory_add",
    "kamailio_memory_search",
    "kamailio_get_info",
]

if _KAMAILIO_AVAILABLE:
    _logger.info("Kamailio adapter configured")
else:
    _logger.debug("Kamailio adapter not configured")
