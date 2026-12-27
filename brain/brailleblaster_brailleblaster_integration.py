"""brailleblaster/brailleblaster integration for OKTIMAS.

brailleblaster/brailleblaster (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/brailleblaster/brailleblaster

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BRAILLEBLASTER_BRAILLEBLASTER_URL',)
_BRAILLEBLASTER_BRAILLEBLASTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BRAILLEBLASTER_BRAILLEBLASTER_ENDPOINT = _val
        break
_BRAILLEBLASTER_BRAILLEBLASTER_AVAILABLE = bool(_BRAILLEBLASTER_BRAILLEBLASTER_ENDPOINT)
_BRAILLEBLASTER_BRAILLEBLASTER_IMPORT_ERROR = None if _BRAILLEBLASTER_BRAILLEBLASTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the brailleblaster/brailleblaster adapter"
)


_logger = logging.getLogger("oktimas.brailleblaster_brailleblaster")


def is_brailleblaster_brailleblaster_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BRAILLEBLASTER_BRAILLEBLASTER_AVAILABLE


def brailleblaster_brailleblaster_memory_add(text: str, namespace: str = "brailleblaster_brailleblaster") -> str:
    """Store a note in the OKTIMAS memory layer under the brailleblaster/brailleblaster namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def brailleblaster_brailleblaster_memory_search(query: str, namespace: str = "brailleblaster_brailleblaster", k: int = 3) -> list:
    """Search OKTIMAS memory for brailleblaster/brailleblaster notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def brailleblaster_brailleblaster_get_info() -> dict:
    """Return brailleblaster/brailleblaster integration info for discovery/registry."""
    return {
        "name": "brailleblaster/brailleblaster",
        "repo": "https://github.com/brailleblaster/brailleblaster",
        "license": "unverified",
        "kind": "adapter",
        "available": _BRAILLEBLASTER_BRAILLEBLASTER_AVAILABLE,
        "load_error": _BRAILLEBLASTER_BRAILLEBLASTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_brailleblaster_brailleblaster_available",
            "brailleblaster_brailleblaster_memory_add",
            "brailleblaster_brailleblaster_memory_search",
        ],
    }


__all__ = [
    "is_brailleblaster_brailleblaster_available",
    "brailleblaster_brailleblaster_memory_add",
    "brailleblaster_brailleblaster_memory_search",
    "brailleblaster_brailleblaster_get_info",
]

if _BRAILLEBLASTER_BRAILLEBLASTER_AVAILABLE:
    _logger.info("brailleblaster/brailleblaster adapter configured")
else:
    _logger.debug("brailleblaster/brailleblaster adapter not configured")
