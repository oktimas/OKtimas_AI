"""heym integration for OKTIMAS.

heym (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/heymrun/heym

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HEYM_URL',)
_HEYM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HEYM_ENDPOINT = _val
        break
_HEYM_AVAILABLE = bool(_HEYM_ENDPOINT)
_HEYM_IMPORT_ERROR = None if _HEYM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the heym adapter"
)


_logger = logging.getLogger("oktimas.heym")


def is_heym_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HEYM_AVAILABLE


def heym_memory_add(text: str, namespace: str = "heym") -> str:
    """Store a note in the OKTIMAS memory layer under the heym namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def heym_memory_search(query: str, namespace: str = "heym", k: int = 3) -> list:
    """Search OKTIMAS memory for heym notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def heym_get_info() -> dict:
    """Return heym integration info for discovery/registry."""
    return {
        "name": "heym",
        "repo": "https://github.com/heymrun/heym",
        "license": "unverified",
        "kind": "adapter",
        "available": _HEYM_AVAILABLE,
        "load_error": _HEYM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_heym_available",
            "heym_memory_add",
            "heym_memory_search",
        ],
    }


__all__ = [
    "is_heym_available",
    "heym_memory_add",
    "heym_memory_search",
    "heym_get_info",
]

if _HEYM_AVAILABLE:
    _logger.info("heym adapter configured")
else:
    _logger.debug("heym adapter not configured")
