"""ehrbase/EHRbase integration for OKTIMAS.

ehrbase/EHRbase (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ehrbase/ehrbase

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EHRBASE_EHRBASE_URL',)
_EHRBASE_EHRBASE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EHRBASE_EHRBASE_ENDPOINT = _val
        break
_EHRBASE_EHRBASE_AVAILABLE = bool(_EHRBASE_EHRBASE_ENDPOINT)
_EHRBASE_EHRBASE_IMPORT_ERROR = None if _EHRBASE_EHRBASE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ehrbase/EHRbase adapter"
)


_logger = logging.getLogger("oktimas.ehrbase_ehrbase")


def is_ehrbase_ehrbase_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EHRBASE_EHRBASE_AVAILABLE


def ehrbase_ehrbase_memory_add(text: str, namespace: str = "ehrbase_ehrbase") -> str:
    """Store a note in the OKTIMAS memory layer under the ehrbase/EHRbase namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ehrbase_ehrbase_memory_search(query: str, namespace: str = "ehrbase_ehrbase", k: int = 3) -> list:
    """Search OKTIMAS memory for ehrbase/EHRbase notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ehrbase_ehrbase_get_info() -> dict:
    """Return ehrbase/EHRbase integration info for discovery/registry."""
    return {
        "name": "ehrbase/EHRbase",
        "repo": "https://github.com/ehrbase/ehrbase",
        "license": "unverified",
        "kind": "adapter",
        "available": _EHRBASE_EHRBASE_AVAILABLE,
        "load_error": _EHRBASE_EHRBASE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ehrbase_ehrbase_available",
            "ehrbase_ehrbase_memory_add",
            "ehrbase_ehrbase_memory_search",
        ],
    }


__all__ = [
    "is_ehrbase_ehrbase_available",
    "ehrbase_ehrbase_memory_add",
    "ehrbase_ehrbase_memory_search",
    "ehrbase_ehrbase_get_info",
]

if _EHRBASE_EHRBASE_AVAILABLE:
    _logger.info("ehrbase/EHRbase adapter configured")
else:
    _logger.debug("ehrbase/EHRbase adapter not configured")
