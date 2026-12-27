"""Azure/opendigitaltwins-dtdl integration for OKTIMAS.

Azure/opendigitaltwins-dtdl (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Azure/opendigitaltwins-dtdl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AZURE_OPENDIGITALTWINS_DTDL_URL',)
_AZURE_OPENDIGITALTWINS_DTDL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AZURE_OPENDIGITALTWINS_DTDL_ENDPOINT = _val
        break
_AZURE_OPENDIGITALTWINS_DTDL_AVAILABLE = bool(_AZURE_OPENDIGITALTWINS_DTDL_ENDPOINT)
_AZURE_OPENDIGITALTWINS_DTDL_IMPORT_ERROR = None if _AZURE_OPENDIGITALTWINS_DTDL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Azure/opendigitaltwins-dtdl adapter"
)


_logger = logging.getLogger("oktimas.azure_opendigitaltwins_dtdl")


def is_azure_opendigitaltwins_dtdl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AZURE_OPENDIGITALTWINS_DTDL_AVAILABLE


def azure_opendigitaltwins_dtdl_memory_add(text: str, namespace: str = "azure_opendigitaltwins_dtdl") -> str:
    """Store a note in the OKTIMAS memory layer under the Azure/opendigitaltwins-dtdl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def azure_opendigitaltwins_dtdl_memory_search(query: str, namespace: str = "azure_opendigitaltwins_dtdl", k: int = 3) -> list:
    """Search OKTIMAS memory for Azure/opendigitaltwins-dtdl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def azure_opendigitaltwins_dtdl_get_info() -> dict:
    """Return Azure/opendigitaltwins-dtdl integration info for discovery/registry."""
    return {
        "name": "Azure/opendigitaltwins-dtdl",
        "repo": "https://github.com/Azure/opendigitaltwins-dtdl",
        "license": "unverified",
        "kind": "adapter",
        "available": _AZURE_OPENDIGITALTWINS_DTDL_AVAILABLE,
        "load_error": _AZURE_OPENDIGITALTWINS_DTDL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_azure_opendigitaltwins_dtdl_available",
            "azure_opendigitaltwins_dtdl_memory_add",
            "azure_opendigitaltwins_dtdl_memory_search",
        ],
    }


__all__ = [
    "is_azure_opendigitaltwins_dtdl_available",
    "azure_opendigitaltwins_dtdl_memory_add",
    "azure_opendigitaltwins_dtdl_memory_search",
    "azure_opendigitaltwins_dtdl_get_info",
]

if _AZURE_OPENDIGITALTWINS_DTDL_AVAILABLE:
    _logger.info("Azure/opendigitaltwins-dtdl adapter configured")
else:
    _logger.debug("Azure/opendigitaltwins-dtdl adapter not configured")
