"""OATutor integration for OKTIMAS.

OATutor (unverified) [1431] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CAHLR/OATutor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OATUTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OATUTOR_ENDPOINT = _val
        break
_OATUTOR_AVAILABLE = bool(_OATUTOR_ENDPOINT)
_OATUTOR_IMPORT_ERROR = None if _OATUTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OATutor adapter"
)


_logger = logging.getLogger("oktimas.oatutor")


def is_oatutor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OATUTOR_AVAILABLE


def oatutor_memory_add(text: str, namespace: str = "oatutor") -> str:
    """Store a note in the OKTIMAS memory layer under the OATutor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oatutor_memory_search(query: str, namespace: str = "oatutor", k: int = 3) -> list:
    """Search OKTIMAS memory for OATutor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oatutor_get_info() -> dict:
    """Return OATutor integration info for discovery/registry."""
    return {
        "name": "OATutor",
        "repo": "https://github.com/CAHLR/OATutor",
        "license": "unverified",
        "kind": "adapter",
        "available": _OATUTOR_AVAILABLE,
        "load_error": _OATUTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_oatutor_available",
            "oatutor_memory_add",
            "oatutor_memory_search",
        ],
    }


__all__ = [
    "is_oatutor_available",
    "oatutor_memory_add",
    "oatutor_memory_search",
    "oatutor_get_info",
]

if _OATUTOR_AVAILABLE:
    _logger.info("OATutor adapter configured")
else:
    _logger.debug("OATutor adapter not configured")
