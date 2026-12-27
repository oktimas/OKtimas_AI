"""beads integration for OKTIMAS.

beads (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gastownhall/beads

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BEADS_URL',)
_BEADS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BEADS_ENDPOINT = _val
        break
_BEADS_AVAILABLE = bool(_BEADS_ENDPOINT)
_BEADS_IMPORT_ERROR = None if _BEADS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the beads adapter"
)


_logger = logging.getLogger("oktimas.beads")


def is_beads_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BEADS_AVAILABLE


def beads_memory_add(text: str, namespace: str = "beads") -> str:
    """Store a note in the OKTIMAS memory layer under the beads namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def beads_memory_search(query: str, namespace: str = "beads", k: int = 3) -> list:
    """Search OKTIMAS memory for beads notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def beads_get_info() -> dict:
    """Return beads integration info for discovery/registry."""
    return {
        "name": "beads",
        "repo": "https://github.com/gastownhall/beads",
        "license": "unverified",
        "kind": "adapter",
        "available": _BEADS_AVAILABLE,
        "load_error": _BEADS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_beads_available",
            "beads_memory_add",
            "beads_memory_search",
        ],
    }


__all__ = [
    "is_beads_available",
    "beads_memory_add",
    "beads_memory_search",
    "beads_get_info",
]

if _BEADS_AVAILABLE:
    _logger.info("beads adapter configured")
else:
    _logger.debug("beads adapter not configured")
