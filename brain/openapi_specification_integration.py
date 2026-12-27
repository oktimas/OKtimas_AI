"""OpenAPI Specification integration for OKTIMAS.

OpenAPI Specification (unverified) [535] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OAI/OpenAPI-Specification

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENAPI_SPECIFICATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENAPI_SPECIFICATION_ENDPOINT = _val
        break
_OPENAPI_SPECIFICATION_AVAILABLE = bool(_OPENAPI_SPECIFICATION_ENDPOINT)
_OPENAPI_SPECIFICATION_IMPORT_ERROR = None if _OPENAPI_SPECIFICATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenAPI Specification adapter"
)


_logger = logging.getLogger("oktimas.openapi_specification")


def is_openapi_specification_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENAPI_SPECIFICATION_AVAILABLE


def openapi_specification_memory_add(text: str, namespace: str = "openapi_specification") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenAPI Specification namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openapi_specification_memory_search(query: str, namespace: str = "openapi_specification", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenAPI Specification notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openapi_specification_get_info() -> dict:
    """Return OpenAPI Specification integration info for discovery/registry."""
    return {
        "name": "OpenAPI Specification",
        "repo": "https://github.com/OAI/OpenAPI-Specification",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENAPI_SPECIFICATION_AVAILABLE,
        "load_error": _OPENAPI_SPECIFICATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openapi_specification_available",
            "openapi_specification_memory_add",
            "openapi_specification_memory_search",
        ],
    }


__all__ = [
    "is_openapi_specification_available",
    "openapi_specification_memory_add",
    "openapi_specification_memory_search",
    "openapi_specification_get_info",
]

if _OPENAPI_SPECIFICATION_AVAILABLE:
    _logger.info("OpenAPI Specification adapter configured")
else:
    _logger.debug("OpenAPI Specification adapter not configured")
