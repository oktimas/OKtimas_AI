"""OpenMontage integration for OKTIMAS.

OpenMontage (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenMontageInc/OpenMontage

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENMONTAGE_URL',)
_OPENMONTAGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENMONTAGE_ENDPOINT = _val
        break
_OPENMONTAGE_AVAILABLE = bool(_OPENMONTAGE_ENDPOINT)
_OPENMONTAGE_IMPORT_ERROR = None if _OPENMONTAGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenMontage adapter"
)


_logger = logging.getLogger("oktimas.openmontage")


def is_openmontage_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENMONTAGE_AVAILABLE


def openmontage_memory_add(text: str, namespace: str = "openmontage") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenMontage namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openmontage_memory_search(query: str, namespace: str = "openmontage", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenMontage notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openmontage_get_info() -> dict:
    """Return OpenMontage integration info for discovery/registry."""
    return {
        "name": "OpenMontage",
        "repo": "https://github.com/OpenMontageInc/OpenMontage",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENMONTAGE_AVAILABLE,
        "load_error": _OPENMONTAGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openmontage_available",
            "openmontage_memory_add",
            "openmontage_memory_search",
        ],
    }


__all__ = [
    "is_openmontage_available",
    "openmontage_memory_add",
    "openmontage_memory_search",
    "openmontage_get_info",
]

if _OPENMONTAGE_AVAILABLE:
    _logger.info("OpenMontage adapter configured")
else:
    _logger.debug("OpenMontage adapter not configured")
