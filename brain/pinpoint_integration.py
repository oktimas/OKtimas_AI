"""pinpoint integration for OKTIMAS.

pinpoint (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pinpoint-apm/pinpoint

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PINPOINT_URL',)
_PINPOINT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PINPOINT_ENDPOINT = _val
        break
_PINPOINT_AVAILABLE = bool(_PINPOINT_ENDPOINT)
_PINPOINT_IMPORT_ERROR = None if _PINPOINT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pinpoint adapter"
)


_logger = logging.getLogger("oktimas.pinpoint")


def is_pinpoint_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PINPOINT_AVAILABLE


def pinpoint_memory_add(text: str, namespace: str = "pinpoint") -> str:
    """Store a note in the OKTIMAS memory layer under the pinpoint namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pinpoint_memory_search(query: str, namespace: str = "pinpoint", k: int = 3) -> list:
    """Search OKTIMAS memory for pinpoint notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pinpoint_get_info() -> dict:
    """Return pinpoint integration info for discovery/registry."""
    return {
        "name": "pinpoint",
        "repo": "https://github.com/pinpoint-apm/pinpoint",
        "license": "unverified",
        "kind": "adapter",
        "available": _PINPOINT_AVAILABLE,
        "load_error": _PINPOINT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pinpoint_available",
            "pinpoint_memory_add",
            "pinpoint_memory_search",
        ],
    }


__all__ = [
    "is_pinpoint_available",
    "pinpoint_memory_add",
    "pinpoint_memory_search",
    "pinpoint_get_info",
]

if _PINPOINT_AVAILABLE:
    _logger.info("pinpoint adapter configured")
else:
    _logger.debug("pinpoint adapter not configured")
