"""OxyGent integration for OKTIMAS.

OxyGent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jd-opensource/OxyGent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OXYGENT_URL',)
_OXYGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OXYGENT_ENDPOINT = _val
        break
_OXYGENT_AVAILABLE = bool(_OXYGENT_ENDPOINT)
_OXYGENT_IMPORT_ERROR = None if _OXYGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OxyGent adapter"
)


_logger = logging.getLogger("oktimas.oxygent")


def is_oxygent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OXYGENT_AVAILABLE


def oxygent_memory_add(text: str, namespace: str = "oxygent") -> str:
    """Store a note in the OKTIMAS memory layer under the OxyGent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oxygent_memory_search(query: str, namespace: str = "oxygent", k: int = 3) -> list:
    """Search OKTIMAS memory for OxyGent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oxygent_get_info() -> dict:
    """Return OxyGent integration info for discovery/registry."""
    return {
        "name": "OxyGent",
        "repo": "https://github.com/jd-opensource/OxyGent",
        "license": "unverified",
        "kind": "adapter",
        "available": _OXYGENT_AVAILABLE,
        "load_error": _OXYGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_oxygent_available",
            "oxygent_memory_add",
            "oxygent_memory_search",
        ],
    }


__all__ = [
    "is_oxygent_available",
    "oxygent_memory_add",
    "oxygent_memory_search",
    "oxygent_get_info",
]

if _OXYGENT_AVAILABLE:
    _logger.info("OxyGent adapter configured")
else:
    _logger.debug("OxyGent adapter not configured")
