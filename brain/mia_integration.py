"""MIA integration for OKTIMAS.

MIA (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ecnu-sii/mia

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MIA_URL',)
_MIA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MIA_ENDPOINT = _val
        break
_MIA_AVAILABLE = bool(_MIA_ENDPOINT)
_MIA_IMPORT_ERROR = None if _MIA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MIA adapter"
)


_logger = logging.getLogger("oktimas.mia")


def is_mia_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MIA_AVAILABLE


def mia_memory_add(text: str, namespace: str = "mia") -> str:
    """Store a note in the OKTIMAS memory layer under the MIA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mia_memory_search(query: str, namespace: str = "mia", k: int = 3) -> list:
    """Search OKTIMAS memory for MIA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mia_get_info() -> dict:
    """Return MIA integration info for discovery/registry."""
    return {
        "name": "MIA",
        "repo": "https://github.com/ecnu-sii/mia",
        "license": "unverified",
        "kind": "adapter",
        "available": _MIA_AVAILABLE,
        "load_error": _MIA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mia_available",
            "mia_memory_add",
            "mia_memory_search",
        ],
    }


__all__ = [
    "is_mia_available",
    "mia_memory_add",
    "mia_memory_search",
    "mia_get_info",
]

if _MIA_AVAILABLE:
    _logger.info("MIA adapter configured")
else:
    _logger.debug("MIA adapter not configured")
