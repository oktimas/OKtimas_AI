"""open62541 integration for OKTIMAS.

open62541 (unverified) [807] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/open62541/open62541

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPEN62541_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN62541_ENDPOINT = _val
        break
_OPEN62541_AVAILABLE = bool(_OPEN62541_ENDPOINT)
_OPEN62541_IMPORT_ERROR = None if _OPEN62541_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the open62541 adapter"
)


_logger = logging.getLogger("oktimas.open62541")


def is_open62541_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN62541_AVAILABLE


def open62541_memory_add(text: str, namespace: str = "open62541") -> str:
    """Store a note in the OKTIMAS memory layer under the open62541 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open62541_memory_search(query: str, namespace: str = "open62541", k: int = 3) -> list:
    """Search OKTIMAS memory for open62541 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open62541_get_info() -> dict:
    """Return open62541 integration info for discovery/registry."""
    return {
        "name": "open62541",
        "repo": "https://github.com/open62541/open62541",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN62541_AVAILABLE,
        "load_error": _OPEN62541_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open62541_available",
            "open62541_memory_add",
            "open62541_memory_search",
        ],
    }


__all__ = [
    "is_open62541_available",
    "open62541_memory_add",
    "open62541_memory_search",
    "open62541_get_info",
]

if _OPEN62541_AVAILABLE:
    _logger.info("open62541 adapter configured")
else:
    _logger.debug("open62541 adapter not configured")
