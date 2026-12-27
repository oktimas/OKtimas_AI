"""doca integration for OKTIMAS.

doca (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/workhold/doca

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOCA_URL',)
_DOCA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCA_ENDPOINT = _val
        break
_DOCA_AVAILABLE = bool(_DOCA_ENDPOINT)
_DOCA_IMPORT_ERROR = None if _DOCA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the doca adapter"
)


_logger = logging.getLogger("oktimas.doca")


def is_doca_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCA_AVAILABLE


def doca_memory_add(text: str, namespace: str = "doca") -> str:
    """Store a note in the OKTIMAS memory layer under the doca namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def doca_memory_search(query: str, namespace: str = "doca", k: int = 3) -> list:
    """Search OKTIMAS memory for doca notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def doca_get_info() -> dict:
    """Return doca integration info for discovery/registry."""
    return {
        "name": "doca",
        "repo": "https://github.com/workhold/doca",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOCA_AVAILABLE,
        "load_error": _DOCA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_doca_available",
            "doca_memory_add",
            "doca_memory_search",
        ],
    }


__all__ = [
    "is_doca_available",
    "doca_memory_add",
    "doca_memory_search",
    "doca_get_info",
]

if _DOCA_AVAILABLE:
    _logger.info("doca adapter configured")
else:
    _logger.debug("doca adapter not configured")
