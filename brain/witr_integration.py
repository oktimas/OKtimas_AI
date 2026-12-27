"""witr integration for OKTIMAS.

witr (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pranshuparmar/witr

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WITR_URL',)
_WITR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WITR_ENDPOINT = _val
        break
_WITR_AVAILABLE = bool(_WITR_ENDPOINT)
_WITR_IMPORT_ERROR = None if _WITR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the witr adapter"
)


_logger = logging.getLogger("oktimas.witr")


def is_witr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WITR_AVAILABLE


def witr_memory_add(text: str, namespace: str = "witr") -> str:
    """Store a note in the OKTIMAS memory layer under the witr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def witr_memory_search(query: str, namespace: str = "witr", k: int = 3) -> list:
    """Search OKTIMAS memory for witr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def witr_get_info() -> dict:
    """Return witr integration info for discovery/registry."""
    return {
        "name": "witr",
        "repo": "https://github.com/pranshuparmar/witr",
        "license": "unverified",
        "kind": "adapter",
        "available": _WITR_AVAILABLE,
        "load_error": _WITR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_witr_available",
            "witr_memory_add",
            "witr_memory_search",
        ],
    }


__all__ = [
    "is_witr_available",
    "witr_memory_add",
    "witr_memory_search",
    "witr_get_info",
]

if _WITR_AVAILABLE:
    _logger.info("witr adapter configured")
else:
    _logger.debug("witr adapter not configured")
