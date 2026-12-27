"""CalebBell/ht integration for OKTIMAS.

CalebBell/ht (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CalebBell/ht

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CALEBBELL_HT_URL',)
_CALEBBELL_HT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CALEBBELL_HT_ENDPOINT = _val
        break
_CALEBBELL_HT_AVAILABLE = bool(_CALEBBELL_HT_ENDPOINT)
_CALEBBELL_HT_IMPORT_ERROR = None if _CALEBBELL_HT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CalebBell/ht adapter"
)


_logger = logging.getLogger("oktimas.calebbell_ht")


def is_calebbell_ht_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CALEBBELL_HT_AVAILABLE


def calebbell_ht_memory_add(text: str, namespace: str = "calebbell_ht") -> str:
    """Store a note in the OKTIMAS memory layer under the CalebBell/ht namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def calebbell_ht_memory_search(query: str, namespace: str = "calebbell_ht", k: int = 3) -> list:
    """Search OKTIMAS memory for CalebBell/ht notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def calebbell_ht_get_info() -> dict:
    """Return CalebBell/ht integration info for discovery/registry."""
    return {
        "name": "CalebBell/ht",
        "repo": "https://github.com/CalebBell/ht",
        "license": "unverified",
        "kind": "adapter",
        "available": _CALEBBELL_HT_AVAILABLE,
        "load_error": _CALEBBELL_HT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_calebbell_ht_available",
            "calebbell_ht_memory_add",
            "calebbell_ht_memory_search",
        ],
    }


__all__ = [
    "is_calebbell_ht_available",
    "calebbell_ht_memory_add",
    "calebbell_ht_memory_search",
    "calebbell_ht_get_info",
]

if _CALEBBELL_HT_AVAILABLE:
    _logger.info("CalebBell/ht adapter configured")
else:
    _logger.debug("CalebBell/ht adapter not configured")
