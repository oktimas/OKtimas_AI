"""OpenStreetMap Website integration for OKTIMAS.

OpenStreetMap Website (unverified) [778] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openstreetmap/openstreetmap-website

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENSTREETMAP_WEBSITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSTREETMAP_WEBSITE_ENDPOINT = _val
        break
_OPENSTREETMAP_WEBSITE_AVAILABLE = bool(_OPENSTREETMAP_WEBSITE_ENDPOINT)
_OPENSTREETMAP_WEBSITE_IMPORT_ERROR = None if _OPENSTREETMAP_WEBSITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenStreetMap Website adapter"
)


_logger = logging.getLogger("oktimas.openstreetmap_website")


def is_openstreetmap_website_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSTREETMAP_WEBSITE_AVAILABLE


def openstreetmap_website_memory_add(text: str, namespace: str = "openstreetmap_website") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenStreetMap Website namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openstreetmap_website_memory_search(query: str, namespace: str = "openstreetmap_website", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenStreetMap Website notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openstreetmap_website_get_info() -> dict:
    """Return OpenStreetMap Website integration info for discovery/registry."""
    return {
        "name": "OpenStreetMap Website",
        "repo": "https://github.com/openstreetmap/openstreetmap-website",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSTREETMAP_WEBSITE_AVAILABLE,
        "load_error": _OPENSTREETMAP_WEBSITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openstreetmap_website_available",
            "openstreetmap_website_memory_add",
            "openstreetmap_website_memory_search",
        ],
    }


__all__ = [
    "is_openstreetmap_website_available",
    "openstreetmap_website_memory_add",
    "openstreetmap_website_memory_search",
    "openstreetmap_website_get_info",
]

if _OPENSTREETMAP_WEBSITE_AVAILABLE:
    _logger.info("OpenStreetMap Website adapter configured")
else:
    _logger.debug("OpenStreetMap Website adapter not configured")
