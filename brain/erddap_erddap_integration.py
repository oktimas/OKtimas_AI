"""ERDDAP/erddap integration for OKTIMAS.

ERDDAP/erddap (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ERDDAP/erddap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ERDDAP_ERDDAP_URL',)
_ERDDAP_ERDDAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ERDDAP_ERDDAP_ENDPOINT = _val
        break
_ERDDAP_ERDDAP_AVAILABLE = bool(_ERDDAP_ERDDAP_ENDPOINT)
_ERDDAP_ERDDAP_IMPORT_ERROR = None if _ERDDAP_ERDDAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ERDDAP/erddap adapter"
)


_logger = logging.getLogger("oktimas.erddap_erddap")


def is_erddap_erddap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ERDDAP_ERDDAP_AVAILABLE


def erddap_erddap_memory_add(text: str, namespace: str = "erddap_erddap") -> str:
    """Store a note in the OKTIMAS memory layer under the ERDDAP/erddap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def erddap_erddap_memory_search(query: str, namespace: str = "erddap_erddap", k: int = 3) -> list:
    """Search OKTIMAS memory for ERDDAP/erddap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def erddap_erddap_get_info() -> dict:
    """Return ERDDAP/erddap integration info for discovery/registry."""
    return {
        "name": "ERDDAP/erddap",
        "repo": "https://github.com/ERDDAP/erddap",
        "license": "unverified",
        "kind": "adapter",
        "available": _ERDDAP_ERDDAP_AVAILABLE,
        "load_error": _ERDDAP_ERDDAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_erddap_erddap_available",
            "erddap_erddap_memory_add",
            "erddap_erddap_memory_search",
        ],
    }


__all__ = [
    "is_erddap_erddap_available",
    "erddap_erddap_memory_add",
    "erddap_erddap_memory_search",
    "erddap_erddap_get_info",
]

if _ERDDAP_ERDDAP_AVAILABLE:
    _logger.info("ERDDAP/erddap adapter configured")
else:
    _logger.debug("ERDDAP/erddap adapter not configured")
