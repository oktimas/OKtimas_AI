"""OpenCTI-Platform/connectors integration for OKTIMAS.

OpenCTI-Platform/connectors (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenCTI-Platform/connectors

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCTI_PLATFORM_CONNECTORS_URL',)
_OPENCTI_PLATFORM_CONNECTORS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCTI_PLATFORM_CONNECTORS_ENDPOINT = _val
        break
_OPENCTI_PLATFORM_CONNECTORS_AVAILABLE = bool(_OPENCTI_PLATFORM_CONNECTORS_ENDPOINT)
_OPENCTI_PLATFORM_CONNECTORS_IMPORT_ERROR = None if _OPENCTI_PLATFORM_CONNECTORS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenCTI-Platform/connectors adapter"
)


_logger = logging.getLogger("oktimas.opencti_platform_connectors")


def is_opencti_platform_connectors_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCTI_PLATFORM_CONNECTORS_AVAILABLE


def opencti_platform_connectors_memory_add(text: str, namespace: str = "opencti_platform_connectors") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCTI-Platform/connectors namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencti_platform_connectors_memory_search(query: str, namespace: str = "opencti_platform_connectors", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCTI-Platform/connectors notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencti_platform_connectors_get_info() -> dict:
    """Return OpenCTI-Platform/connectors integration info for discovery/registry."""
    return {
        "name": "OpenCTI-Platform/connectors",
        "repo": "https://github.com/OpenCTI-Platform/connectors",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCTI_PLATFORM_CONNECTORS_AVAILABLE,
        "load_error": _OPENCTI_PLATFORM_CONNECTORS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencti_platform_connectors_available",
            "opencti_platform_connectors_memory_add",
            "opencti_platform_connectors_memory_search",
        ],
    }


__all__ = [
    "is_opencti_platform_connectors_available",
    "opencti_platform_connectors_memory_add",
    "opencti_platform_connectors_memory_search",
    "opencti_platform_connectors_get_info",
]

if _OPENCTI_PLATFORM_CONNECTORS_AVAILABLE:
    _logger.info("OpenCTI-Platform/connectors adapter configured")
else:
    _logger.debug("OpenCTI-Platform/connectors adapter not configured")
