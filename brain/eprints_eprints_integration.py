"""eprints/eprints integration for OKTIMAS.

eprints/eprints (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eprints/eprints

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EPRINTS_EPRINTS_URL',)
_EPRINTS_EPRINTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EPRINTS_EPRINTS_ENDPOINT = _val
        break
_EPRINTS_EPRINTS_AVAILABLE = bool(_EPRINTS_EPRINTS_ENDPOINT)
_EPRINTS_EPRINTS_IMPORT_ERROR = None if _EPRINTS_EPRINTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the eprints/eprints adapter"
)


_logger = logging.getLogger("oktimas.eprints_eprints")


def is_eprints_eprints_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EPRINTS_EPRINTS_AVAILABLE


def eprints_eprints_memory_add(text: str, namespace: str = "eprints_eprints") -> str:
    """Store a note in the OKTIMAS memory layer under the eprints/eprints namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eprints_eprints_memory_search(query: str, namespace: str = "eprints_eprints", k: int = 3) -> list:
    """Search OKTIMAS memory for eprints/eprints notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eprints_eprints_get_info() -> dict:
    """Return eprints/eprints integration info for discovery/registry."""
    return {
        "name": "eprints/eprints",
        "repo": "https://github.com/eprints/eprints",
        "license": "unverified",
        "kind": "adapter",
        "available": _EPRINTS_EPRINTS_AVAILABLE,
        "load_error": _EPRINTS_EPRINTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eprints_eprints_available",
            "eprints_eprints_memory_add",
            "eprints_eprints_memory_search",
        ],
    }


__all__ = [
    "is_eprints_eprints_available",
    "eprints_eprints_memory_add",
    "eprints_eprints_memory_search",
    "eprints_eprints_get_info",
]

if _EPRINTS_EPRINTS_AVAILABLE:
    _logger.info("eprints/eprints adapter configured")
else:
    _logger.debug("eprints/eprints adapter not configured")
