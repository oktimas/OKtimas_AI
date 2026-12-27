"""PartyKit integration for OKTIMAS.

PartyKit (unverified) [440] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/partykit/partykit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PARTYKIT_URL',)
_PARTYKIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PARTYKIT_ENDPOINT = _val
        break
_PARTYKIT_AVAILABLE = bool(_PARTYKIT_ENDPOINT)
_PARTYKIT_IMPORT_ERROR = None if _PARTYKIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PartyKit adapter"
)


_logger = logging.getLogger("oktimas.partykit")


def is_partykit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PARTYKIT_AVAILABLE


def partykit_memory_add(text: str, namespace: str = "partykit") -> str:
    """Store a note in the OKTIMAS memory layer under the PartyKit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def partykit_memory_search(query: str, namespace: str = "partykit", k: int = 3) -> list:
    """Search OKTIMAS memory for PartyKit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def partykit_get_info() -> dict:
    """Return PartyKit integration info for discovery/registry."""
    return {
        "name": "PartyKit",
        "repo": "https://github.com/partykit/partykit",
        "license": "unverified",
        "kind": "adapter",
        "available": _PARTYKIT_AVAILABLE,
        "load_error": _PARTYKIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_partykit_available",
            "partykit_memory_add",
            "partykit_memory_search",
        ],
    }


__all__ = [
    "is_partykit_available",
    "partykit_memory_add",
    "partykit_memory_search",
    "partykit_get_info",
]

if _PARTYKIT_AVAILABLE:
    _logger.info("PartyKit adapter configured")
else:
    _logger.debug("PartyKit adapter not configured")
