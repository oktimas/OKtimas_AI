"""LibrePCB/LibrePCB integration for OKTIMAS.

LibrePCB/LibrePCB (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LibrePCB/LibrePCB

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBREPCB_LIBREPCB_URL',)
_LIBREPCB_LIBREPCB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBREPCB_LIBREPCB_ENDPOINT = _val
        break
_LIBREPCB_LIBREPCB_AVAILABLE = bool(_LIBREPCB_LIBREPCB_ENDPOINT)
_LIBREPCB_LIBREPCB_IMPORT_ERROR = None if _LIBREPCB_LIBREPCB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LibrePCB/LibrePCB adapter"
)


_logger = logging.getLogger("oktimas.librepcb_librepcb")


def is_librepcb_librepcb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBREPCB_LIBREPCB_AVAILABLE


def librepcb_librepcb_memory_add(text: str, namespace: str = "librepcb_librepcb") -> str:
    """Store a note in the OKTIMAS memory layer under the LibrePCB/LibrePCB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def librepcb_librepcb_memory_search(query: str, namespace: str = "librepcb_librepcb", k: int = 3) -> list:
    """Search OKTIMAS memory for LibrePCB/LibrePCB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def librepcb_librepcb_get_info() -> dict:
    """Return LibrePCB/LibrePCB integration info for discovery/registry."""
    return {
        "name": "LibrePCB/LibrePCB",
        "repo": "https://github.com/LibrePCB/LibrePCB",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBREPCB_LIBREPCB_AVAILABLE,
        "load_error": _LIBREPCB_LIBREPCB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_librepcb_librepcb_available",
            "librepcb_librepcb_memory_add",
            "librepcb_librepcb_memory_search",
        ],
    }


__all__ = [
    "is_librepcb_librepcb_available",
    "librepcb_librepcb_memory_add",
    "librepcb_librepcb_memory_search",
    "librepcb_librepcb_get_info",
]

if _LIBREPCB_LIBREPCB_AVAILABLE:
    _logger.info("LibrePCB/LibrePCB adapter configured")
else:
    _logger.debug("LibrePCB/LibrePCB adapter not configured")
