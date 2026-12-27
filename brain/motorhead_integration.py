"""Motorhead integration for OKTIMAS.

Motorhead (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getmetal/motorhead

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOTORHEAD_URL',)
_MOTORHEAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOTORHEAD_ENDPOINT = _val
        break
_MOTORHEAD_AVAILABLE = bool(_MOTORHEAD_ENDPOINT)
_MOTORHEAD_IMPORT_ERROR = None if _MOTORHEAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Motorhead adapter"
)


_logger = logging.getLogger("oktimas.motorhead")


def is_motorhead_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOTORHEAD_AVAILABLE


def motorhead_memory_add(text: str, namespace: str = "motorhead") -> str:
    """Store a note in the OKTIMAS memory layer under the Motorhead namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def motorhead_memory_search(query: str, namespace: str = "motorhead", k: int = 3) -> list:
    """Search OKTIMAS memory for Motorhead notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def motorhead_get_info() -> dict:
    """Return Motorhead integration info for discovery/registry."""
    return {
        "name": "Motorhead",
        "repo": "https://github.com/getmetal/motorhead",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOTORHEAD_AVAILABLE,
        "load_error": _MOTORHEAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_motorhead_available",
            "motorhead_memory_add",
            "motorhead_memory_search",
        ],
    }


__all__ = [
    "is_motorhead_available",
    "motorhead_memory_add",
    "motorhead_memory_search",
    "motorhead_get_info",
]

if _MOTORHEAD_AVAILABLE:
    _logger.info("Motorhead adapter configured")
else:
    _logger.debug("Motorhead adapter not configured")
