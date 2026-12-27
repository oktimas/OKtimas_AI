"""openmolar/openmolar integration for OKTIMAS.

openmolar/openmolar (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openmolar/openmolar

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENMOLAR_OPENMOLAR_URL',)
_OPENMOLAR_OPENMOLAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENMOLAR_OPENMOLAR_ENDPOINT = _val
        break
_OPENMOLAR_OPENMOLAR_AVAILABLE = bool(_OPENMOLAR_OPENMOLAR_ENDPOINT)
_OPENMOLAR_OPENMOLAR_IMPORT_ERROR = None if _OPENMOLAR_OPENMOLAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openmolar/openmolar adapter"
)


_logger = logging.getLogger("oktimas.openmolar_openmolar")


def is_openmolar_openmolar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENMOLAR_OPENMOLAR_AVAILABLE


def openmolar_openmolar_memory_add(text: str, namespace: str = "openmolar_openmolar") -> str:
    """Store a note in the OKTIMAS memory layer under the openmolar/openmolar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openmolar_openmolar_memory_search(query: str, namespace: str = "openmolar_openmolar", k: int = 3) -> list:
    """Search OKTIMAS memory for openmolar/openmolar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openmolar_openmolar_get_info() -> dict:
    """Return openmolar/openmolar integration info for discovery/registry."""
    return {
        "name": "openmolar/openmolar",
        "repo": "https://github.com/openmolar/openmolar",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENMOLAR_OPENMOLAR_AVAILABLE,
        "load_error": _OPENMOLAR_OPENMOLAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openmolar_openmolar_available",
            "openmolar_openmolar_memory_add",
            "openmolar_openmolar_memory_search",
        ],
    }


__all__ = [
    "is_openmolar_openmolar_available",
    "openmolar_openmolar_memory_add",
    "openmolar_openmolar_memory_search",
    "openmolar_openmolar_get_info",
]

if _OPENMOLAR_OPENMOLAR_AVAILABLE:
    _logger.info("openmolar/openmolar adapter configured")
else:
    _logger.debug("openmolar/openmolar adapter not configured")
