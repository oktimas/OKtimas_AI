"""hapifhir/hapi-fhir integration for OKTIMAS.

hapifhir/hapi-fhir (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hapifhir/hapi-fhir

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HAPIFHIR_HAPI_FHIR_URL',)
_HAPIFHIR_HAPI_FHIR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HAPIFHIR_HAPI_FHIR_ENDPOINT = _val
        break
_HAPIFHIR_HAPI_FHIR_AVAILABLE = bool(_HAPIFHIR_HAPI_FHIR_ENDPOINT)
_HAPIFHIR_HAPI_FHIR_IMPORT_ERROR = None if _HAPIFHIR_HAPI_FHIR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hapifhir/hapi-fhir adapter"
)


_logger = logging.getLogger("oktimas.hapifhir_hapi_fhir")


def is_hapifhir_hapi_fhir_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HAPIFHIR_HAPI_FHIR_AVAILABLE


def hapifhir_hapi_fhir_memory_add(text: str, namespace: str = "hapifhir_hapi_fhir") -> str:
    """Store a note in the OKTIMAS memory layer under the hapifhir/hapi-fhir namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hapifhir_hapi_fhir_memory_search(query: str, namespace: str = "hapifhir_hapi_fhir", k: int = 3) -> list:
    """Search OKTIMAS memory for hapifhir/hapi-fhir notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hapifhir_hapi_fhir_get_info() -> dict:
    """Return hapifhir/hapi-fhir integration info for discovery/registry."""
    return {
        "name": "hapifhir/hapi-fhir",
        "repo": "https://github.com/hapifhir/hapi-fhir",
        "license": "unverified",
        "kind": "adapter",
        "available": _HAPIFHIR_HAPI_FHIR_AVAILABLE,
        "load_error": _HAPIFHIR_HAPI_FHIR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hapifhir_hapi_fhir_available",
            "hapifhir_hapi_fhir_memory_add",
            "hapifhir_hapi_fhir_memory_search",
        ],
    }


__all__ = [
    "is_hapifhir_hapi_fhir_available",
    "hapifhir_hapi_fhir_memory_add",
    "hapifhir_hapi_fhir_memory_search",
    "hapifhir_hapi_fhir_get_info",
]

if _HAPIFHIR_HAPI_FHIR_AVAILABLE:
    _logger.info("hapifhir/hapi-fhir adapter configured")
else:
    _logger.debug("hapifhir/hapi-fhir adapter not configured")
