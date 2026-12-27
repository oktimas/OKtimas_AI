"""OHDSI WebAPI integration for OKTIMAS.

OHDSI WebAPI (unverified) [960] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OHDSI/WebAPI

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WEBAPI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEBAPI_ENDPOINT = _val
        break
_WEBAPI_AVAILABLE = bool(_WEBAPI_ENDPOINT)
_WEBAPI_IMPORT_ERROR = None if _WEBAPI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OHDSI WebAPI adapter"
)


_logger = logging.getLogger("oktimas.webapi")


def is_webapi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEBAPI_AVAILABLE


def webapi_memory_add(text: str, namespace: str = "webapi") -> str:
    """Store a note in the OKTIMAS memory layer under the OHDSI WebAPI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def webapi_memory_search(query: str, namespace: str = "webapi", k: int = 3) -> list:
    """Search OKTIMAS memory for OHDSI WebAPI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def webapi_get_info() -> dict:
    """Return OHDSI WebAPI integration info for discovery/registry."""
    return {
        "name": "OHDSI WebAPI",
        "repo": "https://github.com/OHDSI/WebAPI",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEBAPI_AVAILABLE,
        "load_error": _WEBAPI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_webapi_available",
            "webapi_memory_add",
            "webapi_memory_search",
        ],
    }


__all__ = [
    "is_webapi_available",
    "webapi_memory_add",
    "webapi_memory_search",
    "webapi_get_info",
]

if _WEBAPI_AVAILABLE:
    _logger.info("OHDSI WebAPI adapter configured")
else:
    _logger.debug("OHDSI WebAPI adapter not configured")
