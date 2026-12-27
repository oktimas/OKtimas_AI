"""offerPilot integration for OKTIMAS.

offerPilot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/offercontext/offerPilot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OFFERPILOT_URL',)
_OFFERPILOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OFFERPILOT_ENDPOINT = _val
        break
_OFFERPILOT_AVAILABLE = bool(_OFFERPILOT_ENDPOINT)
_OFFERPILOT_IMPORT_ERROR = None if _OFFERPILOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the offerPilot adapter"
)


_logger = logging.getLogger("oktimas.offerpilot")


def is_offerpilot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OFFERPILOT_AVAILABLE


def offerpilot_memory_add(text: str, namespace: str = "offerpilot") -> str:
    """Store a note in the OKTIMAS memory layer under the offerPilot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def offerpilot_memory_search(query: str, namespace: str = "offerpilot", k: int = 3) -> list:
    """Search OKTIMAS memory for offerPilot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def offerpilot_get_info() -> dict:
    """Return offerPilot integration info for discovery/registry."""
    return {
        "name": "offerPilot",
        "repo": "https://github.com/offercontext/offerPilot",
        "license": "unverified",
        "kind": "adapter",
        "available": _OFFERPILOT_AVAILABLE,
        "load_error": _OFFERPILOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_offerpilot_available",
            "offerpilot_memory_add",
            "offerpilot_memory_search",
        ],
    }


__all__ = [
    "is_offerpilot_available",
    "offerpilot_memory_add",
    "offerpilot_memory_search",
    "offerpilot_get_info",
]

if _OFFERPILOT_AVAILABLE:
    _logger.info("offerPilot adapter configured")
else:
    _logger.debug("offerPilot adapter not configured")
