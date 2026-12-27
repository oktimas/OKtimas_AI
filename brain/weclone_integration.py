"""WeClone integration for OKTIMAS.

WeClone (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xming521/weclone

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WECLONE_URL',)
_WECLONE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WECLONE_ENDPOINT = _val
        break
_WECLONE_AVAILABLE = bool(_WECLONE_ENDPOINT)
_WECLONE_IMPORT_ERROR = None if _WECLONE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WeClone adapter"
)


_logger = logging.getLogger("oktimas.weclone")


def is_weclone_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WECLONE_AVAILABLE


def weclone_memory_add(text: str, namespace: str = "weclone") -> str:
    """Store a note in the OKTIMAS memory layer under the WeClone namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def weclone_memory_search(query: str, namespace: str = "weclone", k: int = 3) -> list:
    """Search OKTIMAS memory for WeClone notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def weclone_get_info() -> dict:
    """Return WeClone integration info for discovery/registry."""
    return {
        "name": "WeClone",
        "repo": "https://github.com/xming521/weclone",
        "license": "unverified",
        "kind": "adapter",
        "available": _WECLONE_AVAILABLE,
        "load_error": _WECLONE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_weclone_available",
            "weclone_memory_add",
            "weclone_memory_search",
        ],
    }


__all__ = [
    "is_weclone_available",
    "weclone_memory_add",
    "weclone_memory_search",
    "weclone_get_info",
]

if _WECLONE_AVAILABLE:
    _logger.info("WeClone adapter configured")
else:
    _logger.debug("WeClone adapter not configured")
