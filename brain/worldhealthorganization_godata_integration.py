"""WorldHealthOrganization/godata integration for OKTIMAS.

WorldHealthOrganization/godata (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/WorldHealthOrganization/godata

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WORLDHEALTHORGANIZATION_GODATA_URL',)
_WORLDHEALTHORGANIZATION_GODATA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WORLDHEALTHORGANIZATION_GODATA_ENDPOINT = _val
        break
_WORLDHEALTHORGANIZATION_GODATA_AVAILABLE = bool(_WORLDHEALTHORGANIZATION_GODATA_ENDPOINT)
_WORLDHEALTHORGANIZATION_GODATA_IMPORT_ERROR = None if _WORLDHEALTHORGANIZATION_GODATA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WorldHealthOrganization/godata adapter"
)


_logger = logging.getLogger("oktimas.worldhealthorganization_godata")


def is_worldhealthorganization_godata_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WORLDHEALTHORGANIZATION_GODATA_AVAILABLE


def worldhealthorganization_godata_memory_add(text: str, namespace: str = "worldhealthorganization_godata") -> str:
    """Store a note in the OKTIMAS memory layer under the WorldHealthOrganization/godata namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def worldhealthorganization_godata_memory_search(query: str, namespace: str = "worldhealthorganization_godata", k: int = 3) -> list:
    """Search OKTIMAS memory for WorldHealthOrganization/godata notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def worldhealthorganization_godata_get_info() -> dict:
    """Return WorldHealthOrganization/godata integration info for discovery/registry."""
    return {
        "name": "WorldHealthOrganization/godata",
        "repo": "https://github.com/WorldHealthOrganization/godata",
        "license": "unverified",
        "kind": "adapter",
        "available": _WORLDHEALTHORGANIZATION_GODATA_AVAILABLE,
        "load_error": _WORLDHEALTHORGANIZATION_GODATA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_worldhealthorganization_godata_available",
            "worldhealthorganization_godata_memory_add",
            "worldhealthorganization_godata_memory_search",
        ],
    }


__all__ = [
    "is_worldhealthorganization_godata_available",
    "worldhealthorganization_godata_memory_add",
    "worldhealthorganization_godata_memory_search",
    "worldhealthorganization_godata_get_info",
]

if _WORLDHEALTHORGANIZATION_GODATA_AVAILABLE:
    _logger.info("WorldHealthOrganization/godata adapter configured")
else:
    _logger.debug("WorldHealthOrganization/godata adapter not configured")
