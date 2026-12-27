"""ioos/erddapy integration for OKTIMAS.

ioos/erddapy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ioos/erddapy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IOOS_ERDDAPY_URL',)
_IOOS_ERDDAPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IOOS_ERDDAPY_ENDPOINT = _val
        break
_IOOS_ERDDAPY_AVAILABLE = bool(_IOOS_ERDDAPY_ENDPOINT)
_IOOS_ERDDAPY_IMPORT_ERROR = None if _IOOS_ERDDAPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ioos/erddapy adapter"
)


_logger = logging.getLogger("oktimas.ioos_erddapy")


def is_ioos_erddapy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IOOS_ERDDAPY_AVAILABLE


def ioos_erddapy_memory_add(text: str, namespace: str = "ioos_erddapy") -> str:
    """Store a note in the OKTIMAS memory layer under the ioos/erddapy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ioos_erddapy_memory_search(query: str, namespace: str = "ioos_erddapy", k: int = 3) -> list:
    """Search OKTIMAS memory for ioos/erddapy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ioos_erddapy_get_info() -> dict:
    """Return ioos/erddapy integration info for discovery/registry."""
    return {
        "name": "ioos/erddapy",
        "repo": "https://github.com/ioos/erddapy",
        "license": "unverified",
        "kind": "adapter",
        "available": _IOOS_ERDDAPY_AVAILABLE,
        "load_error": _IOOS_ERDDAPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ioos_erddapy_available",
            "ioos_erddapy_memory_add",
            "ioos_erddapy_memory_search",
        ],
    }


__all__ = [
    "is_ioos_erddapy_available",
    "ioos_erddapy_memory_add",
    "ioos_erddapy_memory_search",
    "ioos_erddapy_get_info",
]

if _IOOS_ERDDAPY_AVAILABLE:
    _logger.info("ioos/erddapy adapter configured")
else:
    _logger.debug("ioos/erddapy adapter not configured")
