"""GDACS/gdacs integration for OKTIMAS.

GDACS/gdacs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GDACS/gdacs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GDACS_GDACS_URL',)
_GDACS_GDACS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GDACS_GDACS_ENDPOINT = _val
        break
_GDACS_GDACS_AVAILABLE = bool(_GDACS_GDACS_ENDPOINT)
_GDACS_GDACS_IMPORT_ERROR = None if _GDACS_GDACS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GDACS/gdacs adapter"
)


_logger = logging.getLogger("oktimas.gdacs_gdacs")


def is_gdacs_gdacs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GDACS_GDACS_AVAILABLE


def gdacs_gdacs_memory_add(text: str, namespace: str = "gdacs_gdacs") -> str:
    """Store a note in the OKTIMAS memory layer under the GDACS/gdacs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gdacs_gdacs_memory_search(query: str, namespace: str = "gdacs_gdacs", k: int = 3) -> list:
    """Search OKTIMAS memory for GDACS/gdacs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gdacs_gdacs_get_info() -> dict:
    """Return GDACS/gdacs integration info for discovery/registry."""
    return {
        "name": "GDACS/gdacs",
        "repo": "https://github.com/GDACS/gdacs",
        "license": "unverified",
        "kind": "adapter",
        "available": _GDACS_GDACS_AVAILABLE,
        "load_error": _GDACS_GDACS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gdacs_gdacs_available",
            "gdacs_gdacs_memory_add",
            "gdacs_gdacs_memory_search",
        ],
    }


__all__ = [
    "is_gdacs_gdacs_available",
    "gdacs_gdacs_memory_add",
    "gdacs_gdacs_memory_search",
    "gdacs_gdacs_get_info",
]

if _GDACS_GDACS_AVAILABLE:
    _logger.info("GDACS/gdacs adapter configured")
else:
    _logger.debug("GDACS/gdacs adapter not configured")
