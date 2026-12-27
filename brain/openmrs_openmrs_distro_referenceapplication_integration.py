"""openmrs/openmrs-distro-referenceapplication integration for OKTIMAS.

openmrs/openmrs-distro-referenceapplication (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openmrs/openmrs-distro-referenceapplication

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENMRS_OPENMRS_DISTRO_REFERENCEAPPLICATION_URL',)
_OPENMRS_OPENMRS_DISTRO_REFERENCEAPPLICATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENMRS_OPENMRS_DISTRO_REFERENCEAPPLICATION_ENDPOINT = _val
        break
_OPENMRS_OPENMRS_DISTRO_REFERENCEAPPLICATION_AVAILABLE = bool(_OPENMRS_OPENMRS_DISTRO_REFERENCEAPPLICATION_ENDPOINT)
_OPENMRS_OPENMRS_DISTRO_REFERENCEAPPLICATION_IMPORT_ERROR = None if _OPENMRS_OPENMRS_DISTRO_REFERENCEAPPLICATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openmrs/openmrs-distro-referenceapplication adapter"
)


_logger = logging.getLogger("oktimas.openmrs_openmrs_distro_referenceapplication")


def is_openmrs_openmrs_distro_referenceapplication_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENMRS_OPENMRS_DISTRO_REFERENCEAPPLICATION_AVAILABLE


def openmrs_openmrs_distro_referenceapplication_memory_add(text: str, namespace: str = "openmrs_openmrs_distro_referenceapplication") -> str:
    """Store a note in the OKTIMAS memory layer under the openmrs/openmrs-distro-referenceapplication namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openmrs_openmrs_distro_referenceapplication_memory_search(query: str, namespace: str = "openmrs_openmrs_distro_referenceapplication", k: int = 3) -> list:
    """Search OKTIMAS memory for openmrs/openmrs-distro-referenceapplication notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openmrs_openmrs_distro_referenceapplication_get_info() -> dict:
    """Return openmrs/openmrs-distro-referenceapplication integration info for discovery/registry."""
    return {
        "name": "openmrs/openmrs-distro-referenceapplication",
        "repo": "https://github.com/openmrs/openmrs-distro-referenceapplication",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENMRS_OPENMRS_DISTRO_REFERENCEAPPLICATION_AVAILABLE,
        "load_error": _OPENMRS_OPENMRS_DISTRO_REFERENCEAPPLICATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openmrs_openmrs_distro_referenceapplication_available",
            "openmrs_openmrs_distro_referenceapplication_memory_add",
            "openmrs_openmrs_distro_referenceapplication_memory_search",
        ],
    }


__all__ = [
    "is_openmrs_openmrs_distro_referenceapplication_available",
    "openmrs_openmrs_distro_referenceapplication_memory_add",
    "openmrs_openmrs_distro_referenceapplication_memory_search",
    "openmrs_openmrs_distro_referenceapplication_get_info",
]

if _OPENMRS_OPENMRS_DISTRO_REFERENCEAPPLICATION_AVAILABLE:
    _logger.info("openmrs/openmrs-distro-referenceapplication adapter configured")
else:
    _logger.debug("openmrs/openmrs-distro-referenceapplication adapter not configured")
