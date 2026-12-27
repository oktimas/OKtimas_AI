"""GStreamer integration for OKTIMAS.

GStreamer (unverified) [126] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GStreamer/gstreamer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GSTREAMER_URL',)
_GSTREAMER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GSTREAMER_ENDPOINT = _val
        break
_GSTREAMER_AVAILABLE = bool(_GSTREAMER_ENDPOINT)
_GSTREAMER_IMPORT_ERROR = None if _GSTREAMER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GStreamer adapter"
)


_logger = logging.getLogger("oktimas.gstreamer")


def is_gstreamer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GSTREAMER_AVAILABLE


def gstreamer_memory_add(text: str, namespace: str = "gstreamer") -> str:
    """Store a note in the OKTIMAS memory layer under the GStreamer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gstreamer_memory_search(query: str, namespace: str = "gstreamer", k: int = 3) -> list:
    """Search OKTIMAS memory for GStreamer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gstreamer_get_info() -> dict:
    """Return GStreamer integration info for discovery/registry."""
    return {
        "name": "GStreamer",
        "repo": "https://github.com/GStreamer/gstreamer",
        "license": "unverified",
        "kind": "adapter",
        "available": _GSTREAMER_AVAILABLE,
        "load_error": _GSTREAMER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gstreamer_available",
            "gstreamer_memory_add",
            "gstreamer_memory_search",
        ],
    }


__all__ = [
    "is_gstreamer_available",
    "gstreamer_memory_add",
    "gstreamer_memory_search",
    "gstreamer_get_info",
]

if _GSTREAMER_AVAILABLE:
    _logger.info("GStreamer adapter configured")
else:
    _logger.debug("GStreamer adapter not configured")
