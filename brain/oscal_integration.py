"""oscal integration for OKTIMAS.

oscal (unverified) [1582] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/usnistgov/OSCAL

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OSCAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OSCAL_ENDPOINT = _val
        break
_OSCAL_AVAILABLE = bool(_OSCAL_ENDPOINT)
_OSCAL_IMPORT_ERROR = None if _OSCAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the oscal adapter"
)


_logger = logging.getLogger("oktimas.oscal")


def is_oscal_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OSCAL_AVAILABLE


def oscal_memory_add(text: str, namespace: str = "oscal") -> str:
    """Store a note in the OKTIMAS memory layer under the oscal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oscal_memory_search(query: str, namespace: str = "oscal", k: int = 3) -> list:
    """Search OKTIMAS memory for oscal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oscal_get_info() -> dict:
    """Return oscal integration info for discovery/registry."""
    return {
        "name": "oscal",
        "repo": "https://github.com/usnistgov/OSCAL",
        "license": "unverified",
        "kind": "adapter",
        "available": _OSCAL_AVAILABLE,
        "load_error": _OSCAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_oscal_available",
            "oscal_memory_add",
            "oscal_memory_search",
        ],
    }


__all__ = [
    "is_oscal_available",
    "oscal_memory_add",
    "oscal_memory_search",
    "oscal_get_info",
]

if _OSCAL_AVAILABLE:
    _logger.info("oscal adapter configured")
else:
    _logger.debug("oscal adapter not configured")
