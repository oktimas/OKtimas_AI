"""artefactual/archivematica integration for OKTIMAS.

artefactual/archivematica (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/artefactual/archivematica

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARTEFACTUAL_ARCHIVEMATICA_URL',)
_ARTEFACTUAL_ARCHIVEMATICA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARTEFACTUAL_ARCHIVEMATICA_ENDPOINT = _val
        break
_ARTEFACTUAL_ARCHIVEMATICA_AVAILABLE = bool(_ARTEFACTUAL_ARCHIVEMATICA_ENDPOINT)
_ARTEFACTUAL_ARCHIVEMATICA_IMPORT_ERROR = None if _ARTEFACTUAL_ARCHIVEMATICA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the artefactual/archivematica adapter"
)


_logger = logging.getLogger("oktimas.artefactual_archivematica")


def is_artefactual_archivematica_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARTEFACTUAL_ARCHIVEMATICA_AVAILABLE


def artefactual_archivematica_memory_add(text: str, namespace: str = "artefactual_archivematica") -> str:
    """Store a note in the OKTIMAS memory layer under the artefactual/archivematica namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def artefactual_archivematica_memory_search(query: str, namespace: str = "artefactual_archivematica", k: int = 3) -> list:
    """Search OKTIMAS memory for artefactual/archivematica notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def artefactual_archivematica_get_info() -> dict:
    """Return artefactual/archivematica integration info for discovery/registry."""
    return {
        "name": "artefactual/archivematica",
        "repo": "https://github.com/artefactual/archivematica",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARTEFACTUAL_ARCHIVEMATICA_AVAILABLE,
        "load_error": _ARTEFACTUAL_ARCHIVEMATICA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_artefactual_archivematica_available",
            "artefactual_archivematica_memory_add",
            "artefactual_archivematica_memory_search",
        ],
    }


__all__ = [
    "is_artefactual_archivematica_available",
    "artefactual_archivematica_memory_add",
    "artefactual_archivematica_memory_search",
    "artefactual_archivematica_get_info",
]

if _ARTEFACTUAL_ARCHIVEMATICA_AVAILABLE:
    _logger.info("artefactual/archivematica adapter configured")
else:
    _logger.debug("artefactual/archivematica adapter not configured")
