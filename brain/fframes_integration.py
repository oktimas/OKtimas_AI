"""fframes integration for OKTIMAS.

fframes (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dmtrkovalenko/fframes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FFRAMES_URL',)
_FFRAMES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FFRAMES_ENDPOINT = _val
        break
_FFRAMES_AVAILABLE = bool(_FFRAMES_ENDPOINT)
_FFRAMES_IMPORT_ERROR = None if _FFRAMES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fframes adapter"
)


_logger = logging.getLogger("oktimas.fframes")


def is_fframes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FFRAMES_AVAILABLE


def fframes_memory_add(text: str, namespace: str = "fframes") -> str:
    """Store a note in the OKTIMAS memory layer under the fframes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fframes_memory_search(query: str, namespace: str = "fframes", k: int = 3) -> list:
    """Search OKTIMAS memory for fframes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fframes_get_info() -> dict:
    """Return fframes integration info for discovery/registry."""
    return {
        "name": "fframes",
        "repo": "https://github.com/dmtrkovalenko/fframes",
        "license": "unverified",
        "kind": "adapter",
        "available": _FFRAMES_AVAILABLE,
        "load_error": _FFRAMES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fframes_available",
            "fframes_memory_add",
            "fframes_memory_search",
        ],
    }


__all__ = [
    "is_fframes_available",
    "fframes_memory_add",
    "fframes_memory_search",
    "fframes_get_info",
]

if _FFRAMES_AVAILABLE:
    _logger.info("fframes adapter configured")
else:
    _logger.debug("fframes adapter not configured")
