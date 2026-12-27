"""conduit integration for OKTIMAS.

conduit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cogwheel0/conduit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CONDUIT_URL',)
_CONDUIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONDUIT_ENDPOINT = _val
        break
_CONDUIT_AVAILABLE = bool(_CONDUIT_ENDPOINT)
_CONDUIT_IMPORT_ERROR = None if _CONDUIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the conduit adapter"
)


_logger = logging.getLogger("oktimas.conduit")


def is_conduit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONDUIT_AVAILABLE


def conduit_memory_add(text: str, namespace: str = "conduit") -> str:
    """Store a note in the OKTIMAS memory layer under the conduit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def conduit_memory_search(query: str, namespace: str = "conduit", k: int = 3) -> list:
    """Search OKTIMAS memory for conduit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def conduit_get_info() -> dict:
    """Return conduit integration info for discovery/registry."""
    return {
        "name": "conduit",
        "repo": "https://github.com/cogwheel0/conduit",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONDUIT_AVAILABLE,
        "load_error": _CONDUIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_conduit_available",
            "conduit_memory_add",
            "conduit_memory_search",
        ],
    }


__all__ = [
    "is_conduit_available",
    "conduit_memory_add",
    "conduit_memory_search",
    "conduit_get_info",
]

if _CONDUIT_AVAILABLE:
    _logger.info("conduit adapter configured")
else:
    _logger.debug("conduit adapter not configured")
