"""OpenMRS integration for OKTIMAS.

Medical records REST API.
https://github.com/openmrs/openmrs-core

License: MPL-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENMRS_BASE_URL',)
_OPENMRS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENMRS_ENDPOINT = _val
        break
_OPENMRS_AVAILABLE = bool(_OPENMRS_ENDPOINT)
_OPENMRS_IMPORT_ERROR = None if _OPENMRS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenMRS adapter"
)


_logger = logging.getLogger("oktimas.openmrs")


def is_openmrs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENMRS_AVAILABLE


def openmrs_memory_add(text: str, namespace: str = "openmrs") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenMRS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openmrs_memory_search(query: str, namespace: str = "openmrs", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenMRS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openmrs_get_info() -> dict:
    """Return OpenMRS integration info for discovery/registry."""
    return {
        "name": "OpenMRS",
        "repo": "https://github.com/openmrs/openmrs-core",
        "license": "MPL-2.0",
        "kind": "adapter",
        "available": _OPENMRS_AVAILABLE,
        "load_error": _OPENMRS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openmrs_available",
            "openmrs_memory_add",
            "openmrs_memory_search",
        ],
    }


__all__ = [
    "is_openmrs_available",
    "openmrs_memory_add",
    "openmrs_memory_search",
    "openmrs_get_info",
]

if _OPENMRS_AVAILABLE:
    _logger.info("OpenMRS adapter configured")
else:
    _logger.debug("OpenMRS adapter not configured")
