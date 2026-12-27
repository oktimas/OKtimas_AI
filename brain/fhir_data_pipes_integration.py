"""FHIR Data Pipes integration for OKTIMAS.

FHIR Data Pipes (unverified) [957] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ohs-foundation/fhir-data-pipes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FHIR_DATA_PIPES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FHIR_DATA_PIPES_ENDPOINT = _val
        break
_FHIR_DATA_PIPES_AVAILABLE = bool(_FHIR_DATA_PIPES_ENDPOINT)
_FHIR_DATA_PIPES_IMPORT_ERROR = None if _FHIR_DATA_PIPES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FHIR Data Pipes adapter"
)


_logger = logging.getLogger("oktimas.fhir_data_pipes")


def is_fhir_data_pipes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FHIR_DATA_PIPES_AVAILABLE


def fhir_data_pipes_memory_add(text: str, namespace: str = "fhir_data_pipes") -> str:
    """Store a note in the OKTIMAS memory layer under the FHIR Data Pipes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fhir_data_pipes_memory_search(query: str, namespace: str = "fhir_data_pipes", k: int = 3) -> list:
    """Search OKTIMAS memory for FHIR Data Pipes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fhir_data_pipes_get_info() -> dict:
    """Return FHIR Data Pipes integration info for discovery/registry."""
    return {
        "name": "FHIR Data Pipes",
        "repo": "https://github.com/ohs-foundation/fhir-data-pipes",
        "license": "unverified",
        "kind": "adapter",
        "available": _FHIR_DATA_PIPES_AVAILABLE,
        "load_error": _FHIR_DATA_PIPES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fhir_data_pipes_available",
            "fhir_data_pipes_memory_add",
            "fhir_data_pipes_memory_search",
        ],
    }


__all__ = [
    "is_fhir_data_pipes_available",
    "fhir_data_pipes_memory_add",
    "fhir_data_pipes_memory_search",
    "fhir_data_pipes_get_info",
]

if _FHIR_DATA_PIPES_AVAILABLE:
    _logger.info("FHIR Data Pipes adapter configured")
else:
    _logger.debug("FHIR Data Pipes adapter not configured")
