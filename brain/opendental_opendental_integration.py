"""opendental/opendental integration for OKTIMAS.

opendental/opendental (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opendental/opendental

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENDENTAL_OPENDENTAL_URL',)
_OPENDENTAL_OPENDENTAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENDENTAL_OPENDENTAL_ENDPOINT = _val
        break
_OPENDENTAL_OPENDENTAL_AVAILABLE = bool(_OPENDENTAL_OPENDENTAL_ENDPOINT)
_OPENDENTAL_OPENDENTAL_IMPORT_ERROR = None if _OPENDENTAL_OPENDENTAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opendental/opendental adapter"
)


_logger = logging.getLogger("oktimas.opendental_opendental")


def is_opendental_opendental_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENDENTAL_OPENDENTAL_AVAILABLE


def opendental_opendental_memory_add(text: str, namespace: str = "opendental_opendental") -> str:
    """Store a note in the OKTIMAS memory layer under the opendental/opendental namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opendental_opendental_memory_search(query: str, namespace: str = "opendental_opendental", k: int = 3) -> list:
    """Search OKTIMAS memory for opendental/opendental notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opendental_opendental_get_info() -> dict:
    """Return opendental/opendental integration info for discovery/registry."""
    return {
        "name": "opendental/opendental",
        "repo": "https://github.com/opendental/opendental",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENDENTAL_OPENDENTAL_AVAILABLE,
        "load_error": _OPENDENTAL_OPENDENTAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opendental_opendental_available",
            "opendental_opendental_memory_add",
            "opendental_opendental_memory_search",
        ],
    }


__all__ = [
    "is_opendental_opendental_available",
    "opendental_opendental_memory_add",
    "opendental_opendental_memory_search",
    "opendental_opendental_get_info",
]

if _OPENDENTAL_OPENDENTAL_AVAILABLE:
    _logger.info("opendental/opendental adapter configured")
else:
    _logger.debug("opendental/opendental adapter not configured")
