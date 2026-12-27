"""spire integration for OKTIMAS.

spire (unverified) [1463] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/spiffe/spire

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SPIRE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPIRE_ENDPOINT = _val
        break
_SPIRE_AVAILABLE = bool(_SPIRE_ENDPOINT)
_SPIRE_IMPORT_ERROR = None if _SPIRE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the spire adapter"
)


_logger = logging.getLogger("oktimas.spire")


def is_spire_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPIRE_AVAILABLE


def spire_memory_add(text: str, namespace: str = "spire") -> str:
    """Store a note in the OKTIMAS memory layer under the spire namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spire_memory_search(query: str, namespace: str = "spire", k: int = 3) -> list:
    """Search OKTIMAS memory for spire notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spire_get_info() -> dict:
    """Return spire integration info for discovery/registry."""
    return {
        "name": "spire",
        "repo": "https://github.com/spiffe/spire",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPIRE_AVAILABLE,
        "load_error": _SPIRE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spire_available",
            "spire_memory_add",
            "spire_memory_search",
        ],
    }


__all__ = [
    "is_spire_available",
    "spire_memory_add",
    "spire_memory_search",
    "spire_get_info",
]

if _SPIRE_AVAILABLE:
    _logger.info("spire adapter configured")
else:
    _logger.debug("spire adapter not configured")
