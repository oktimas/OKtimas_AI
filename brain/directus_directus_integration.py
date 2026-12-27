"""directus/directus integration for OKTIMAS.

directus/directus (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/directus/directus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DIRECTUS_DIRECTUS_URL',)
_DIRECTUS_DIRECTUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DIRECTUS_DIRECTUS_ENDPOINT = _val
        break
_DIRECTUS_DIRECTUS_AVAILABLE = bool(_DIRECTUS_DIRECTUS_ENDPOINT)
_DIRECTUS_DIRECTUS_IMPORT_ERROR = None if _DIRECTUS_DIRECTUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the directus/directus adapter"
)


_logger = logging.getLogger("oktimas.directus_directus")


def is_directus_directus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DIRECTUS_DIRECTUS_AVAILABLE


def directus_directus_memory_add(text: str, namespace: str = "directus_directus") -> str:
    """Store a note in the OKTIMAS memory layer under the directus/directus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def directus_directus_memory_search(query: str, namespace: str = "directus_directus", k: int = 3) -> list:
    """Search OKTIMAS memory for directus/directus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def directus_directus_get_info() -> dict:
    """Return directus/directus integration info for discovery/registry."""
    return {
        "name": "directus/directus",
        "repo": "https://github.com/directus/directus",
        "license": "unverified",
        "kind": "adapter",
        "available": _DIRECTUS_DIRECTUS_AVAILABLE,
        "load_error": _DIRECTUS_DIRECTUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_directus_directus_available",
            "directus_directus_memory_add",
            "directus_directus_memory_search",
        ],
    }


__all__ = [
    "is_directus_directus_available",
    "directus_directus_memory_add",
    "directus_directus_memory_search",
    "directus_directus_get_info",
]

if _DIRECTUS_DIRECTUS_AVAILABLE:
    _logger.info("directus/directus adapter configured")
else:
    _logger.debug("directus/directus adapter not configured")
