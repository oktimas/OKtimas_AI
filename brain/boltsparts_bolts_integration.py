"""boltsparts/BOLTS integration for OKTIMAS.

boltsparts/BOLTS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/boltsparts/BOLTS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BOLTSPARTS_BOLTS_URL',)
_BOLTSPARTS_BOLTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOLTSPARTS_BOLTS_ENDPOINT = _val
        break
_BOLTSPARTS_BOLTS_AVAILABLE = bool(_BOLTSPARTS_BOLTS_ENDPOINT)
_BOLTSPARTS_BOLTS_IMPORT_ERROR = None if _BOLTSPARTS_BOLTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the boltsparts/BOLTS adapter"
)


_logger = logging.getLogger("oktimas.boltsparts_bolts")


def is_boltsparts_bolts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOLTSPARTS_BOLTS_AVAILABLE


def boltsparts_bolts_memory_add(text: str, namespace: str = "boltsparts_bolts") -> str:
    """Store a note in the OKTIMAS memory layer under the boltsparts/BOLTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def boltsparts_bolts_memory_search(query: str, namespace: str = "boltsparts_bolts", k: int = 3) -> list:
    """Search OKTIMAS memory for boltsparts/BOLTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def boltsparts_bolts_get_info() -> dict:
    """Return boltsparts/BOLTS integration info for discovery/registry."""
    return {
        "name": "boltsparts/BOLTS",
        "repo": "https://github.com/boltsparts/BOLTS",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOLTSPARTS_BOLTS_AVAILABLE,
        "load_error": _BOLTSPARTS_BOLTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_boltsparts_bolts_available",
            "boltsparts_bolts_memory_add",
            "boltsparts_bolts_memory_search",
        ],
    }


__all__ = [
    "is_boltsparts_bolts_available",
    "boltsparts_bolts_memory_add",
    "boltsparts_bolts_memory_search",
    "boltsparts_bolts_get_info",
]

if _BOLTSPARTS_BOLTS_AVAILABLE:
    _logger.info("boltsparts/BOLTS adapter configured")
else:
    _logger.debug("boltsparts/BOLTS adapter not configured")
