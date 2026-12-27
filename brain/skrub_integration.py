"""skrub integration for OKTIMAS.

skrub (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/skrub-data/skrub

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SKRUB_URL',)
_SKRUB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SKRUB_ENDPOINT = _val
        break
_SKRUB_AVAILABLE = bool(_SKRUB_ENDPOINT)
_SKRUB_IMPORT_ERROR = None if _SKRUB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the skrub adapter"
)


_logger = logging.getLogger("oktimas.skrub")


def is_skrub_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SKRUB_AVAILABLE


def skrub_memory_add(text: str, namespace: str = "skrub") -> str:
    """Store a note in the OKTIMAS memory layer under the skrub namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skrub_memory_search(query: str, namespace: str = "skrub", k: int = 3) -> list:
    """Search OKTIMAS memory for skrub notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skrub_get_info() -> dict:
    """Return skrub integration info for discovery/registry."""
    return {
        "name": "skrub",
        "repo": "https://github.com/skrub-data/skrub",
        "license": "unverified",
        "kind": "adapter",
        "available": _SKRUB_AVAILABLE,
        "load_error": _SKRUB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_skrub_available",
            "skrub_memory_add",
            "skrub_memory_search",
        ],
    }


__all__ = [
    "is_skrub_available",
    "skrub_memory_add",
    "skrub_memory_search",
    "skrub_get_info",
]

if _SKRUB_AVAILABLE:
    _logger.info("skrub adapter configured")
else:
    _logger.debug("skrub adapter not configured")
