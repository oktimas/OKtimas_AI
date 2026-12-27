"""evcc integration for OKTIMAS.

evcc (unverified) [830] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/evcc-io/evcc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_EVCC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVCC_ENDPOINT = _val
        break
_EVCC_AVAILABLE = bool(_EVCC_ENDPOINT)
_EVCC_IMPORT_ERROR = None if _EVCC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the evcc adapter"
)


_logger = logging.getLogger("oktimas.evcc")


def is_evcc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVCC_AVAILABLE


def evcc_memory_add(text: str, namespace: str = "evcc") -> str:
    """Store a note in the OKTIMAS memory layer under the evcc namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evcc_memory_search(query: str, namespace: str = "evcc", k: int = 3) -> list:
    """Search OKTIMAS memory for evcc notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evcc_get_info() -> dict:
    """Return evcc integration info for discovery/registry."""
    return {
        "name": "evcc",
        "repo": "https://github.com/evcc-io/evcc",
        "license": "unverified",
        "kind": "adapter",
        "available": _EVCC_AVAILABLE,
        "load_error": _EVCC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_evcc_available",
            "evcc_memory_add",
            "evcc_memory_search",
        ],
    }


__all__ = [
    "is_evcc_available",
    "evcc_memory_add",
    "evcc_memory_search",
    "evcc_get_info",
]

if _EVCC_AVAILABLE:
    _logger.info("evcc adapter configured")
else:
    _logger.debug("evcc adapter not configured")
