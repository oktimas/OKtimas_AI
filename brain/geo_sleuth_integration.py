"""geo-sleuth integration for OKTIMAS.

geo-sleuth (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/oldcircle/geo-sleuth

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GEO_SLEUTH_URL',)
_GEO_SLEUTH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GEO_SLEUTH_ENDPOINT = _val
        break
_GEO_SLEUTH_AVAILABLE = bool(_GEO_SLEUTH_ENDPOINT)
_GEO_SLEUTH_IMPORT_ERROR = None if _GEO_SLEUTH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the geo-sleuth adapter"
)


_logger = logging.getLogger("oktimas.geo_sleuth")


def is_geo_sleuth_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GEO_SLEUTH_AVAILABLE


def geo_sleuth_memory_add(text: str, namespace: str = "geo_sleuth") -> str:
    """Store a note in the OKTIMAS memory layer under the geo-sleuth namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def geo_sleuth_memory_search(query: str, namespace: str = "geo_sleuth", k: int = 3) -> list:
    """Search OKTIMAS memory for geo-sleuth notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def geo_sleuth_get_info() -> dict:
    """Return geo-sleuth integration info for discovery/registry."""
    return {
        "name": "geo-sleuth",
        "repo": "https://github.com/oldcircle/geo-sleuth",
        "license": "unverified",
        "kind": "adapter",
        "available": _GEO_SLEUTH_AVAILABLE,
        "load_error": _GEO_SLEUTH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_geo_sleuth_available",
            "geo_sleuth_memory_add",
            "geo_sleuth_memory_search",
        ],
    }


__all__ = [
    "is_geo_sleuth_available",
    "geo_sleuth_memory_add",
    "geo_sleuth_memory_search",
    "geo_sleuth_get_info",
]

if _GEO_SLEUTH_AVAILABLE:
    _logger.info("geo-sleuth adapter configured")
else:
    _logger.debug("geo-sleuth adapter not configured")
