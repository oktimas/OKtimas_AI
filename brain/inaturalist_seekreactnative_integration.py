"""inaturalist/SeekReactNative integration for OKTIMAS.

inaturalist/SeekReactNative (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/inaturalist/SeekReactNative

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INATURALIST_SEEKREACTNATIVE_URL',)
_INATURALIST_SEEKREACTNATIVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INATURALIST_SEEKREACTNATIVE_ENDPOINT = _val
        break
_INATURALIST_SEEKREACTNATIVE_AVAILABLE = bool(_INATURALIST_SEEKREACTNATIVE_ENDPOINT)
_INATURALIST_SEEKREACTNATIVE_IMPORT_ERROR = None if _INATURALIST_SEEKREACTNATIVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the inaturalist/SeekReactNative adapter"
)


_logger = logging.getLogger("oktimas.inaturalist_seekreactnative")


def is_inaturalist_seekreactnative_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INATURALIST_SEEKREACTNATIVE_AVAILABLE


def inaturalist_seekreactnative_memory_add(text: str, namespace: str = "inaturalist_seekreactnative") -> str:
    """Store a note in the OKTIMAS memory layer under the inaturalist/SeekReactNative namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def inaturalist_seekreactnative_memory_search(query: str, namespace: str = "inaturalist_seekreactnative", k: int = 3) -> list:
    """Search OKTIMAS memory for inaturalist/SeekReactNative notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def inaturalist_seekreactnative_get_info() -> dict:
    """Return inaturalist/SeekReactNative integration info for discovery/registry."""
    return {
        "name": "inaturalist/SeekReactNative",
        "repo": "https://github.com/inaturalist/SeekReactNative",
        "license": "unverified",
        "kind": "adapter",
        "available": _INATURALIST_SEEKREACTNATIVE_AVAILABLE,
        "load_error": _INATURALIST_SEEKREACTNATIVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_inaturalist_seekreactnative_available",
            "inaturalist_seekreactnative_memory_add",
            "inaturalist_seekreactnative_memory_search",
        ],
    }


__all__ = [
    "is_inaturalist_seekreactnative_available",
    "inaturalist_seekreactnative_memory_add",
    "inaturalist_seekreactnative_memory_search",
    "inaturalist_seekreactnative_get_info",
]

if _INATURALIST_SEEKREACTNATIVE_AVAILABLE:
    _logger.info("inaturalist/SeekReactNative adapter configured")
else:
    _logger.debug("inaturalist/SeekReactNative adapter not configured")
