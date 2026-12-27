"""MROffice integration for OKTIMAS.

MROffice (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xinatian/mroffice

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MROFFICE_URL',)
_MROFFICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MROFFICE_ENDPOINT = _val
        break
_MROFFICE_AVAILABLE = bool(_MROFFICE_ENDPOINT)
_MROFFICE_IMPORT_ERROR = None if _MROFFICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MROffice adapter"
)


_logger = logging.getLogger("oktimas.mroffice")


def is_mroffice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MROFFICE_AVAILABLE


def mroffice_memory_add(text: str, namespace: str = "mroffice") -> str:
    """Store a note in the OKTIMAS memory layer under the MROffice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mroffice_memory_search(query: str, namespace: str = "mroffice", k: int = 3) -> list:
    """Search OKTIMAS memory for MROffice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mroffice_get_info() -> dict:
    """Return MROffice integration info for discovery/registry."""
    return {
        "name": "MROffice",
        "repo": "https://github.com/xinatian/mroffice",
        "license": "unverified",
        "kind": "adapter",
        "available": _MROFFICE_AVAILABLE,
        "load_error": _MROFFICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mroffice_available",
            "mroffice_memory_add",
            "mroffice_memory_search",
        ],
    }


__all__ = [
    "is_mroffice_available",
    "mroffice_memory_add",
    "mroffice_memory_search",
    "mroffice_get_info",
]

if _MROFFICE_AVAILABLE:
    _logger.info("MROffice adapter configured")
else:
    _logger.debug("MROffice adapter not configured")
