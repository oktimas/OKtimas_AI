"""medplum/medplum integration for OKTIMAS.

medplum/medplum (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/medplum/medplum

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEDPLUM_MEDPLUM_URL',)
_MEDPLUM_MEDPLUM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEDPLUM_MEDPLUM_ENDPOINT = _val
        break
_MEDPLUM_MEDPLUM_AVAILABLE = bool(_MEDPLUM_MEDPLUM_ENDPOINT)
_MEDPLUM_MEDPLUM_IMPORT_ERROR = None if _MEDPLUM_MEDPLUM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the medplum/medplum adapter"
)


_logger = logging.getLogger("oktimas.medplum_medplum")


def is_medplum_medplum_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEDPLUM_MEDPLUM_AVAILABLE


def medplum_medplum_memory_add(text: str, namespace: str = "medplum_medplum") -> str:
    """Store a note in the OKTIMAS memory layer under the medplum/medplum namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def medplum_medplum_memory_search(query: str, namespace: str = "medplum_medplum", k: int = 3) -> list:
    """Search OKTIMAS memory for medplum/medplum notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def medplum_medplum_get_info() -> dict:
    """Return medplum/medplum integration info for discovery/registry."""
    return {
        "name": "medplum/medplum",
        "repo": "https://github.com/medplum/medplum",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEDPLUM_MEDPLUM_AVAILABLE,
        "load_error": _MEDPLUM_MEDPLUM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_medplum_medplum_available",
            "medplum_medplum_memory_add",
            "medplum_medplum_memory_search",
        ],
    }


__all__ = [
    "is_medplum_medplum_available",
    "medplum_medplum_memory_add",
    "medplum_medplum_memory_search",
    "medplum_medplum_get_info",
]

if _MEDPLUM_MEDPLUM_AVAILABLE:
    _logger.info("medplum/medplum adapter configured")
else:
    _logger.debug("medplum/medplum adapter not configured")
