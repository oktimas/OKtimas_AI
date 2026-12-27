"""EHRbase integration for OKTIMAS.

openEHR clinical data REST API.
https://github.com/ehrbase/ehrbase

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EHRBASE_BASE_URL',)
_EHRBASE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EHRBASE_ENDPOINT = _val
        break
_EHRBASE_AVAILABLE = bool(_EHRBASE_ENDPOINT)
_EHRBASE_IMPORT_ERROR = None if _EHRBASE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EHRbase adapter"
)


_logger = logging.getLogger("oktimas.ehrbase")


def is_ehrbase_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EHRBASE_AVAILABLE


def ehrbase_memory_add(text: str, namespace: str = "ehrbase") -> str:
    """Store a note in the OKTIMAS memory layer under the EHRbase namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ehrbase_memory_search(query: str, namespace: str = "ehrbase", k: int = 3) -> list:
    """Search OKTIMAS memory for EHRbase notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ehrbase_get_info() -> dict:
    """Return EHRbase integration info for discovery/registry."""
    return {
        "name": "EHRbase",
        "repo": "https://github.com/ehrbase/ehrbase",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _EHRBASE_AVAILABLE,
        "load_error": _EHRBASE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ehrbase_available",
            "ehrbase_memory_add",
            "ehrbase_memory_search",
        ],
    }


__all__ = [
    "is_ehrbase_available",
    "ehrbase_memory_add",
    "ehrbase_memory_search",
    "ehrbase_get_info",
]

if _EHRBASE_AVAILABLE:
    _logger.info("EHRbase adapter configured")
else:
    _logger.debug("EHRbase adapter not configured")
