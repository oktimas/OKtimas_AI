"""gepa integration for OKTIMAS.

gepa (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gepa-ai/gepa

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GEPA_URL',)
_GEPA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GEPA_ENDPOINT = _val
        break
_GEPA_AVAILABLE = bool(_GEPA_ENDPOINT)
_GEPA_IMPORT_ERROR = None if _GEPA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gepa adapter"
)


_logger = logging.getLogger("oktimas.gepa")


def is_gepa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GEPA_AVAILABLE


def gepa_memory_add(text: str, namespace: str = "gepa") -> str:
    """Store a note in the OKTIMAS memory layer under the gepa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gepa_memory_search(query: str, namespace: str = "gepa", k: int = 3) -> list:
    """Search OKTIMAS memory for gepa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gepa_get_info() -> dict:
    """Return gepa integration info for discovery/registry."""
    return {
        "name": "gepa",
        "repo": "https://github.com/gepa-ai/gepa",
        "license": "unverified",
        "kind": "adapter",
        "available": _GEPA_AVAILABLE,
        "load_error": _GEPA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gepa_available",
            "gepa_memory_add",
            "gepa_memory_search",
        ],
    }


__all__ = [
    "is_gepa_available",
    "gepa_memory_add",
    "gepa_memory_search",
    "gepa_get_info",
]

if _GEPA_AVAILABLE:
    _logger.info("gepa adapter configured")
else:
    _logger.debug("gepa adapter not configured")
