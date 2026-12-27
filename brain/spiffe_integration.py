"""spiffe integration for OKTIMAS.

spiffe (unverified) [1462] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/spiffe/spiffe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SPIFFE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPIFFE_ENDPOINT = _val
        break
_SPIFFE_AVAILABLE = bool(_SPIFFE_ENDPOINT)
_SPIFFE_IMPORT_ERROR = None if _SPIFFE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the spiffe adapter"
)


_logger = logging.getLogger("oktimas.spiffe")


def is_spiffe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPIFFE_AVAILABLE


def spiffe_memory_add(text: str, namespace: str = "spiffe") -> str:
    """Store a note in the OKTIMAS memory layer under the spiffe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spiffe_memory_search(query: str, namespace: str = "spiffe", k: int = 3) -> list:
    """Search OKTIMAS memory for spiffe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spiffe_get_info() -> dict:
    """Return spiffe integration info for discovery/registry."""
    return {
        "name": "spiffe",
        "repo": "https://github.com/spiffe/spiffe",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPIFFE_AVAILABLE,
        "load_error": _SPIFFE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spiffe_available",
            "spiffe_memory_add",
            "spiffe_memory_search",
        ],
    }


__all__ = [
    "is_spiffe_available",
    "spiffe_memory_add",
    "spiffe_memory_search",
    "spiffe_get_info",
]

if _SPIFFE_AVAILABLE:
    _logger.info("spiffe adapter configured")
else:
    _logger.debug("spiffe adapter not configured")
