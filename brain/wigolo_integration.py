"""wigolo integration for OKTIMAS.

wigolo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/knockoutez/wigolo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WIGOLO_URL',)
_WIGOLO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WIGOLO_ENDPOINT = _val
        break
_WIGOLO_AVAILABLE = bool(_WIGOLO_ENDPOINT)
_WIGOLO_IMPORT_ERROR = None if _WIGOLO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wigolo adapter"
)


_logger = logging.getLogger("oktimas.wigolo")


def is_wigolo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WIGOLO_AVAILABLE


def wigolo_memory_add(text: str, namespace: str = "wigolo") -> str:
    """Store a note in the OKTIMAS memory layer under the wigolo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wigolo_memory_search(query: str, namespace: str = "wigolo", k: int = 3) -> list:
    """Search OKTIMAS memory for wigolo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wigolo_get_info() -> dict:
    """Return wigolo integration info for discovery/registry."""
    return {
        "name": "wigolo",
        "repo": "https://github.com/knockoutez/wigolo",
        "license": "unverified",
        "kind": "adapter",
        "available": _WIGOLO_AVAILABLE,
        "load_error": _WIGOLO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wigolo_available",
            "wigolo_memory_add",
            "wigolo_memory_search",
        ],
    }


__all__ = [
    "is_wigolo_available",
    "wigolo_memory_add",
    "wigolo_memory_search",
    "wigolo_get_info",
]

if _WIGOLO_AVAILABLE:
    _logger.info("wigolo adapter configured")
else:
    _logger.debug("wigolo adapter not configured")
