"""partkeepr/PartKeepr integration for OKTIMAS.

partkeepr/PartKeepr (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/partkeepr/PartKeepr

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PARTKEEPR_PARTKEEPR_URL',)
_PARTKEEPR_PARTKEEPR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PARTKEEPR_PARTKEEPR_ENDPOINT = _val
        break
_PARTKEEPR_PARTKEEPR_AVAILABLE = bool(_PARTKEEPR_PARTKEEPR_ENDPOINT)
_PARTKEEPR_PARTKEEPR_IMPORT_ERROR = None if _PARTKEEPR_PARTKEEPR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the partkeepr/PartKeepr adapter"
)


_logger = logging.getLogger("oktimas.partkeepr_partkeepr")


def is_partkeepr_partkeepr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PARTKEEPR_PARTKEEPR_AVAILABLE


def partkeepr_partkeepr_memory_add(text: str, namespace: str = "partkeepr_partkeepr") -> str:
    """Store a note in the OKTIMAS memory layer under the partkeepr/PartKeepr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def partkeepr_partkeepr_memory_search(query: str, namespace: str = "partkeepr_partkeepr", k: int = 3) -> list:
    """Search OKTIMAS memory for partkeepr/PartKeepr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def partkeepr_partkeepr_get_info() -> dict:
    """Return partkeepr/PartKeepr integration info for discovery/registry."""
    return {
        "name": "partkeepr/PartKeepr",
        "repo": "https://github.com/partkeepr/PartKeepr",
        "license": "unverified",
        "kind": "adapter",
        "available": _PARTKEEPR_PARTKEEPR_AVAILABLE,
        "load_error": _PARTKEEPR_PARTKEEPR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_partkeepr_partkeepr_available",
            "partkeepr_partkeepr_memory_add",
            "partkeepr_partkeepr_memory_search",
        ],
    }


__all__ = [
    "is_partkeepr_partkeepr_available",
    "partkeepr_partkeepr_memory_add",
    "partkeepr_partkeepr_memory_search",
    "partkeepr_partkeepr_get_info",
]

if _PARTKEEPR_PARTKEEPR_AVAILABLE:
    _logger.info("partkeepr/PartKeepr adapter configured")
else:
    _logger.debug("partkeepr/PartKeepr adapter not configured")
