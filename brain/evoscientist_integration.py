"""EvoScientist integration for OKTIMAS.

EvoScientist (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/evoscientist/evoscientist

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EVOSCIENTIST_URL',)
_EVOSCIENTIST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVOSCIENTIST_ENDPOINT = _val
        break
_EVOSCIENTIST_AVAILABLE = bool(_EVOSCIENTIST_ENDPOINT)
_EVOSCIENTIST_IMPORT_ERROR = None if _EVOSCIENTIST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EvoScientist adapter"
)


_logger = logging.getLogger("oktimas.evoscientist")


def is_evoscientist_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVOSCIENTIST_AVAILABLE


def evoscientist_memory_add(text: str, namespace: str = "evoscientist") -> str:
    """Store a note in the OKTIMAS memory layer under the EvoScientist namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evoscientist_memory_search(query: str, namespace: str = "evoscientist", k: int = 3) -> list:
    """Search OKTIMAS memory for EvoScientist notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evoscientist_get_info() -> dict:
    """Return EvoScientist integration info for discovery/registry."""
    return {
        "name": "EvoScientist",
        "repo": "https://github.com/evoscientist/evoscientist",
        "license": "unverified",
        "kind": "adapter",
        "available": _EVOSCIENTIST_AVAILABLE,
        "load_error": _EVOSCIENTIST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_evoscientist_available",
            "evoscientist_memory_add",
            "evoscientist_memory_search",
        ],
    }


__all__ = [
    "is_evoscientist_available",
    "evoscientist_memory_add",
    "evoscientist_memory_search",
    "evoscientist_get_info",
]

if _EVOSCIENTIST_AVAILABLE:
    _logger.info("EvoScientist adapter configured")
else:
    _logger.debug("EvoScientist adapter not configured")
