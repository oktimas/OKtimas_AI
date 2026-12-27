"""sellbird integration for OKTIMAS.

sellbird (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ethanplusai/sellbird

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SELLBIRD_URL',)
_SELLBIRD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SELLBIRD_ENDPOINT = _val
        break
_SELLBIRD_AVAILABLE = bool(_SELLBIRD_ENDPOINT)
_SELLBIRD_IMPORT_ERROR = None if _SELLBIRD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sellbird adapter"
)


_logger = logging.getLogger("oktimas.sellbird")


def is_sellbird_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SELLBIRD_AVAILABLE


def sellbird_memory_add(text: str, namespace: str = "sellbird") -> str:
    """Store a note in the OKTIMAS memory layer under the sellbird namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sellbird_memory_search(query: str, namespace: str = "sellbird", k: int = 3) -> list:
    """Search OKTIMAS memory for sellbird notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sellbird_get_info() -> dict:
    """Return sellbird integration info for discovery/registry."""
    return {
        "name": "sellbird",
        "repo": "https://github.com/ethanplusai/sellbird",
        "license": "unverified",
        "kind": "adapter",
        "available": _SELLBIRD_AVAILABLE,
        "load_error": _SELLBIRD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sellbird_available",
            "sellbird_memory_add",
            "sellbird_memory_search",
        ],
    }


__all__ = [
    "is_sellbird_available",
    "sellbird_memory_add",
    "sellbird_memory_search",
    "sellbird_get_info",
]

if _SELLBIRD_AVAILABLE:
    _logger.info("sellbird adapter configured")
else:
    _logger.debug("sellbird adapter not configured")
