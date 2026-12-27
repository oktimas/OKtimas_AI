"""szTheory/exifcleaner integration for OKTIMAS.

szTheory/exifcleaner (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/szTheory/exifcleaner

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SZTHEORY_EXIFCLEANER_URL',)
_SZTHEORY_EXIFCLEANER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SZTHEORY_EXIFCLEANER_ENDPOINT = _val
        break
_SZTHEORY_EXIFCLEANER_AVAILABLE = bool(_SZTHEORY_EXIFCLEANER_ENDPOINT)
_SZTHEORY_EXIFCLEANER_IMPORT_ERROR = None if _SZTHEORY_EXIFCLEANER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the szTheory/exifcleaner adapter"
)


_logger = logging.getLogger("oktimas.sztheory_exifcleaner")


def is_sztheory_exifcleaner_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SZTHEORY_EXIFCLEANER_AVAILABLE


def sztheory_exifcleaner_memory_add(text: str, namespace: str = "sztheory_exifcleaner") -> str:
    """Store a note in the OKTIMAS memory layer under the szTheory/exifcleaner namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sztheory_exifcleaner_memory_search(query: str, namespace: str = "sztheory_exifcleaner", k: int = 3) -> list:
    """Search OKTIMAS memory for szTheory/exifcleaner notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sztheory_exifcleaner_get_info() -> dict:
    """Return szTheory/exifcleaner integration info for discovery/registry."""
    return {
        "name": "szTheory/exifcleaner",
        "repo": "https://github.com/szTheory/exifcleaner",
        "license": "unverified",
        "kind": "adapter",
        "available": _SZTHEORY_EXIFCLEANER_AVAILABLE,
        "load_error": _SZTHEORY_EXIFCLEANER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sztheory_exifcleaner_available",
            "sztheory_exifcleaner_memory_add",
            "sztheory_exifcleaner_memory_search",
        ],
    }


__all__ = [
    "is_sztheory_exifcleaner_available",
    "sztheory_exifcleaner_memory_add",
    "sztheory_exifcleaner_memory_search",
    "sztheory_exifcleaner_get_info",
]

if _SZTHEORY_EXIFCLEANER_AVAILABLE:
    _logger.info("szTheory/exifcleaner adapter configured")
else:
    _logger.debug("szTheory/exifcleaner adapter not configured")
