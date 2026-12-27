"""OpenWhisk integration for OKTIMAS.

OpenWhisk (unverified) [362] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/openwhisk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENWHISK_URL',)
_OPENWHISK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENWHISK_ENDPOINT = _val
        break
_OPENWHISK_AVAILABLE = bool(_OPENWHISK_ENDPOINT)
_OPENWHISK_IMPORT_ERROR = None if _OPENWHISK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenWhisk adapter"
)


_logger = logging.getLogger("oktimas.openwhisk")


def is_openwhisk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENWHISK_AVAILABLE


def openwhisk_memory_add(text: str, namespace: str = "openwhisk") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenWhisk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openwhisk_memory_search(query: str, namespace: str = "openwhisk", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenWhisk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openwhisk_get_info() -> dict:
    """Return OpenWhisk integration info for discovery/registry."""
    return {
        "name": "OpenWhisk",
        "repo": "https://github.com/apache/openwhisk",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENWHISK_AVAILABLE,
        "load_error": _OPENWHISK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openwhisk_available",
            "openwhisk_memory_add",
            "openwhisk_memory_search",
        ],
    }


__all__ = [
    "is_openwhisk_available",
    "openwhisk_memory_add",
    "openwhisk_memory_search",
    "openwhisk_get_info",
]

if _OPENWHISK_AVAILABLE:
    _logger.info("OpenWhisk adapter configured")
else:
    _logger.debug("OpenWhisk adapter not configured")
