"""axonhub integration for OKTIMAS.

axonhub (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/looplj/axonhub

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AXONHUB_URL',)
_AXONHUB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AXONHUB_ENDPOINT = _val
        break
_AXONHUB_AVAILABLE = bool(_AXONHUB_ENDPOINT)
_AXONHUB_IMPORT_ERROR = None if _AXONHUB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the axonhub adapter"
)


_logger = logging.getLogger("oktimas.axonhub")


def is_axonhub_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AXONHUB_AVAILABLE


def axonhub_memory_add(text: str, namespace: str = "axonhub") -> str:
    """Store a note in the OKTIMAS memory layer under the axonhub namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def axonhub_memory_search(query: str, namespace: str = "axonhub", k: int = 3) -> list:
    """Search OKTIMAS memory for axonhub notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def axonhub_get_info() -> dict:
    """Return axonhub integration info for discovery/registry."""
    return {
        "name": "axonhub",
        "repo": "https://github.com/looplj/axonhub",
        "license": "unverified",
        "kind": "adapter",
        "available": _AXONHUB_AVAILABLE,
        "load_error": _AXONHUB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_axonhub_available",
            "axonhub_memory_add",
            "axonhub_memory_search",
        ],
    }


__all__ = [
    "is_axonhub_available",
    "axonhub_memory_add",
    "axonhub_memory_search",
    "axonhub_get_info",
]

if _AXONHUB_AVAILABLE:
    _logger.info("axonhub adapter configured")
else:
    _logger.debug("axonhub adapter not configured")
