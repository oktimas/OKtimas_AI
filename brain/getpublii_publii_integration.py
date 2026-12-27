"""GetPublii/Publii integration for OKTIMAS.

GetPublii/Publii (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GetPublii/Publii

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GETPUBLII_PUBLII_URL',)
_GETPUBLII_PUBLII_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GETPUBLII_PUBLII_ENDPOINT = _val
        break
_GETPUBLII_PUBLII_AVAILABLE = bool(_GETPUBLII_PUBLII_ENDPOINT)
_GETPUBLII_PUBLII_IMPORT_ERROR = None if _GETPUBLII_PUBLII_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GetPublii/Publii adapter"
)


_logger = logging.getLogger("oktimas.getpublii_publii")


def is_getpublii_publii_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GETPUBLII_PUBLII_AVAILABLE


def getpublii_publii_memory_add(text: str, namespace: str = "getpublii_publii") -> str:
    """Store a note in the OKTIMAS memory layer under the GetPublii/Publii namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def getpublii_publii_memory_search(query: str, namespace: str = "getpublii_publii", k: int = 3) -> list:
    """Search OKTIMAS memory for GetPublii/Publii notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def getpublii_publii_get_info() -> dict:
    """Return GetPublii/Publii integration info for discovery/registry."""
    return {
        "name": "GetPublii/Publii",
        "repo": "https://github.com/GetPublii/Publii",
        "license": "unverified",
        "kind": "adapter",
        "available": _GETPUBLII_PUBLII_AVAILABLE,
        "load_error": _GETPUBLII_PUBLII_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_getpublii_publii_available",
            "getpublii_publii_memory_add",
            "getpublii_publii_memory_search",
        ],
    }


__all__ = [
    "is_getpublii_publii_available",
    "getpublii_publii_memory_add",
    "getpublii_publii_memory_search",
    "getpublii_publii_get_info",
]

if _GETPUBLII_PUBLII_AVAILABLE:
    _logger.info("GetPublii/Publii adapter configured")
else:
    _logger.debug("GetPublii/Publii adapter not configured")
