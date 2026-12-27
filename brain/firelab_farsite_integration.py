"""firelab/farsite integration for OKTIMAS.

firelab/farsite (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/firelab/farsite

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FIRELAB_FARSITE_URL',)
_FIRELAB_FARSITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIRELAB_FARSITE_ENDPOINT = _val
        break
_FIRELAB_FARSITE_AVAILABLE = bool(_FIRELAB_FARSITE_ENDPOINT)
_FIRELAB_FARSITE_IMPORT_ERROR = None if _FIRELAB_FARSITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the firelab/farsite adapter"
)


_logger = logging.getLogger("oktimas.firelab_farsite")


def is_firelab_farsite_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIRELAB_FARSITE_AVAILABLE


def firelab_farsite_memory_add(text: str, namespace: str = "firelab_farsite") -> str:
    """Store a note in the OKTIMAS memory layer under the firelab/farsite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firelab_farsite_memory_search(query: str, namespace: str = "firelab_farsite", k: int = 3) -> list:
    """Search OKTIMAS memory for firelab/farsite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def firelab_farsite_get_info() -> dict:
    """Return firelab/farsite integration info for discovery/registry."""
    return {
        "name": "firelab/farsite",
        "repo": "https://github.com/firelab/farsite",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIRELAB_FARSITE_AVAILABLE,
        "load_error": _FIRELAB_FARSITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_firelab_farsite_available",
            "firelab_farsite_memory_add",
            "firelab_farsite_memory_search",
        ],
    }


__all__ = [
    "is_firelab_farsite_available",
    "firelab_farsite_memory_add",
    "firelab_farsite_memory_search",
    "firelab_farsite_get_info",
]

if _FIRELAB_FARSITE_AVAILABLE:
    _logger.info("firelab/farsite adapter configured")
else:
    _logger.debug("firelab/farsite adapter not configured")
