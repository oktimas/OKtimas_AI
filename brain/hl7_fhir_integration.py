"""HL7/fhir integration for OKTIMAS.

HL7/fhir (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/HL7/fhir

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HL7_FHIR_URL',)
_HL7_FHIR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HL7_FHIR_ENDPOINT = _val
        break
_HL7_FHIR_AVAILABLE = bool(_HL7_FHIR_ENDPOINT)
_HL7_FHIR_IMPORT_ERROR = None if _HL7_FHIR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HL7/fhir adapter"
)


_logger = logging.getLogger("oktimas.hl7_fhir")


def is_hl7_fhir_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HL7_FHIR_AVAILABLE


def hl7_fhir_memory_add(text: str, namespace: str = "hl7_fhir") -> str:
    """Store a note in the OKTIMAS memory layer under the HL7/fhir namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hl7_fhir_memory_search(query: str, namespace: str = "hl7_fhir", k: int = 3) -> list:
    """Search OKTIMAS memory for HL7/fhir notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hl7_fhir_get_info() -> dict:
    """Return HL7/fhir integration info for discovery/registry."""
    return {
        "name": "HL7/fhir",
        "repo": "https://github.com/HL7/fhir",
        "license": "unverified",
        "kind": "adapter",
        "available": _HL7_FHIR_AVAILABLE,
        "load_error": _HL7_FHIR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hl7_fhir_available",
            "hl7_fhir_memory_add",
            "hl7_fhir_memory_search",
        ],
    }


__all__ = [
    "is_hl7_fhir_available",
    "hl7_fhir_memory_add",
    "hl7_fhir_memory_search",
    "hl7_fhir_get_info",
]

if _HL7_FHIR_AVAILABLE:
    _logger.info("HL7/fhir adapter configured")
else:
    _logger.debug("HL7/fhir adapter not configured")
