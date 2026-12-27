"""PuLID integration for OKTIMAS.

PuLID (unverified) [575] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ToTheBeginning/PuLID

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PULID_URL',)
_PULID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PULID_ENDPOINT = _val
        break
_PULID_AVAILABLE = bool(_PULID_ENDPOINT)
_PULID_IMPORT_ERROR = None if _PULID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PuLID adapter"
)


_logger = logging.getLogger("oktimas.pulid")


def is_pulid_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PULID_AVAILABLE


def pulid_memory_add(text: str, namespace: str = "pulid") -> str:
    """Store a note in the OKTIMAS memory layer under the PuLID namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pulid_memory_search(query: str, namespace: str = "pulid", k: int = 3) -> list:
    """Search OKTIMAS memory for PuLID notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pulid_get_info() -> dict:
    """Return PuLID integration info for discovery/registry."""
    return {
        "name": "PuLID",
        "repo": "https://github.com/ToTheBeginning/PuLID",
        "license": "unverified",
        "kind": "adapter",
        "available": _PULID_AVAILABLE,
        "load_error": _PULID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pulid_available",
            "pulid_memory_add",
            "pulid_memory_search",
        ],
    }


__all__ = [
    "is_pulid_available",
    "pulid_memory_add",
    "pulid_memory_search",
    "pulid_get_info",
]

if _PULID_AVAILABLE:
    _logger.info("PuLID adapter configured")
else:
    _logger.debug("PuLID adapter not configured")
