"""gbif/gbif-api integration for OKTIMAS.

gbif/gbif-api (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gbif/gbif-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GBIF_GBIF_API_URL',)
_GBIF_GBIF_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GBIF_GBIF_API_ENDPOINT = _val
        break
_GBIF_GBIF_API_AVAILABLE = bool(_GBIF_GBIF_API_ENDPOINT)
_GBIF_GBIF_API_IMPORT_ERROR = None if _GBIF_GBIF_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gbif/gbif-api adapter"
)


_logger = logging.getLogger("oktimas.gbif_gbif_api")


def is_gbif_gbif_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GBIF_GBIF_API_AVAILABLE


def gbif_gbif_api_memory_add(text: str, namespace: str = "gbif_gbif_api") -> str:
    """Store a note in the OKTIMAS memory layer under the gbif/gbif-api namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gbif_gbif_api_memory_search(query: str, namespace: str = "gbif_gbif_api", k: int = 3) -> list:
    """Search OKTIMAS memory for gbif/gbif-api notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gbif_gbif_api_get_info() -> dict:
    """Return gbif/gbif-api integration info for discovery/registry."""
    return {
        "name": "gbif/gbif-api",
        "repo": "https://github.com/gbif/gbif-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _GBIF_GBIF_API_AVAILABLE,
        "load_error": _GBIF_GBIF_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gbif_gbif_api_available",
            "gbif_gbif_api_memory_add",
            "gbif_gbif_api_memory_search",
        ],
    }


__all__ = [
    "is_gbif_gbif_api_available",
    "gbif_gbif_api_memory_add",
    "gbif_gbif_api_memory_search",
    "gbif_gbif_api_get_info",
]

if _GBIF_GBIF_API_AVAILABLE:
    _logger.info("gbif/gbif-api adapter configured")
else:
    _logger.debug("gbif/gbif-api adapter not configured")
