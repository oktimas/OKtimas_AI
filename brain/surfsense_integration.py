"""SurfSense integration for OKTIMAS.

SurfSense (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modsetter/surfsense

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SURFSENSE_URL',)
_SURFSENSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SURFSENSE_ENDPOINT = _val
        break
_SURFSENSE_AVAILABLE = bool(_SURFSENSE_ENDPOINT)
_SURFSENSE_IMPORT_ERROR = None if _SURFSENSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SurfSense adapter"
)


_logger = logging.getLogger("oktimas.surfsense")


def is_surfsense_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SURFSENSE_AVAILABLE


def surfsense_memory_add(text: str, namespace: str = "surfsense") -> str:
    """Store a note in the OKTIMAS memory layer under the SurfSense namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def surfsense_memory_search(query: str, namespace: str = "surfsense", k: int = 3) -> list:
    """Search OKTIMAS memory for SurfSense notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def surfsense_get_info() -> dict:
    """Return SurfSense integration info for discovery/registry."""
    return {
        "name": "SurfSense",
        "repo": "https://github.com/modsetter/surfsense",
        "license": "unverified",
        "kind": "adapter",
        "available": _SURFSENSE_AVAILABLE,
        "load_error": _SURFSENSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_surfsense_available",
            "surfsense_memory_add",
            "surfsense_memory_search",
        ],
    }


__all__ = [
    "is_surfsense_available",
    "surfsense_memory_add",
    "surfsense_memory_search",
    "surfsense_get_info",
]

if _SURFSENSE_AVAILABLE:
    _logger.info("SurfSense adapter configured")
else:
    _logger.debug("SurfSense adapter not configured")
