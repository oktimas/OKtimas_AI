"""ClinicalBERT integration for OKTIMAS.

ClinicalBERT (unverified) [969] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EmilyAlsentzer/clinicalBERT

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CLINICALBERT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLINICALBERT_ENDPOINT = _val
        break
_CLINICALBERT_AVAILABLE = bool(_CLINICALBERT_ENDPOINT)
_CLINICALBERT_IMPORT_ERROR = None if _CLINICALBERT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ClinicalBERT adapter"
)


_logger = logging.getLogger("oktimas.clinicalbert")


def is_clinicalbert_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLINICALBERT_AVAILABLE


def clinicalbert_memory_add(text: str, namespace: str = "clinicalbert") -> str:
    """Store a note in the OKTIMAS memory layer under the ClinicalBERT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def clinicalbert_memory_search(query: str, namespace: str = "clinicalbert", k: int = 3) -> list:
    """Search OKTIMAS memory for ClinicalBERT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def clinicalbert_get_info() -> dict:
    """Return ClinicalBERT integration info for discovery/registry."""
    return {
        "name": "ClinicalBERT",
        "repo": "https://github.com/EmilyAlsentzer/clinicalBERT",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLINICALBERT_AVAILABLE,
        "load_error": _CLINICALBERT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_clinicalbert_available",
            "clinicalbert_memory_add",
            "clinicalbert_memory_search",
        ],
    }


__all__ = [
    "is_clinicalbert_available",
    "clinicalbert_memory_add",
    "clinicalbert_memory_search",
    "clinicalbert_get_info",
]

if _CLINICALBERT_AVAILABLE:
    _logger.info("ClinicalBERT adapter configured")
else:
    _logger.debug("ClinicalBERT adapter not configured")
