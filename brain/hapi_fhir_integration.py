"""HAPI FHIR integration for OKTIMAS.

FHIR server REST operations.
https://github.com/hapifhir/hapi-fhir

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HAPI_FHIR_BASE_URL',)
_HAPI_FHIR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HAPI_FHIR_ENDPOINT = _val
        break
_HAPI_FHIR_AVAILABLE = bool(_HAPI_FHIR_ENDPOINT)
_HAPI_FHIR_IMPORT_ERROR = None if _HAPI_FHIR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HAPI FHIR adapter"
)


_logger = logging.getLogger("oktimas.hapi_fhir")


def is_hapi_fhir_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HAPI_FHIR_AVAILABLE


def hapi_fhir_memory_add(text: str, namespace: str = "hapi_fhir") -> str:
    """Store a note in the OKTIMAS memory layer under the HAPI FHIR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hapi_fhir_memory_search(query: str, namespace: str = "hapi_fhir", k: int = 3) -> list:
    """Search OKTIMAS memory for HAPI FHIR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hapi_fhir_get_info() -> dict:
    """Return HAPI FHIR integration info for discovery/registry."""
    return {
        "name": "HAPI FHIR",
        "repo": "https://github.com/hapifhir/hapi-fhir",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _HAPI_FHIR_AVAILABLE,
        "load_error": _HAPI_FHIR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hapi_fhir_available",
            "hapi_fhir_memory_add",
            "hapi_fhir_memory_search",
        ],
    }


__all__ = [
    "is_hapi_fhir_available",
    "hapi_fhir_memory_add",
    "hapi_fhir_memory_search",
    "hapi_fhir_get_info",
]

if _HAPI_FHIR_AVAILABLE:
    _logger.info("HAPI FHIR adapter configured")
else:
    _logger.debug("HAPI FHIR adapter not configured")
