"""MedSAM integration for OKTIMAS.

MedSAM (unverified) [937] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bowang-lab/MedSAM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MEDSAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEDSAM_ENDPOINT = _val
        break
_MEDSAM_AVAILABLE = bool(_MEDSAM_ENDPOINT)
_MEDSAM_IMPORT_ERROR = None if _MEDSAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MedSAM adapter"
)


_logger = logging.getLogger("oktimas.medsam")


def is_medsam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEDSAM_AVAILABLE


def medsam_memory_add(text: str, namespace: str = "medsam") -> str:
    """Store a note in the OKTIMAS memory layer under the MedSAM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def medsam_memory_search(query: str, namespace: str = "medsam", k: int = 3) -> list:
    """Search OKTIMAS memory for MedSAM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def medsam_get_info() -> dict:
    """Return MedSAM integration info for discovery/registry."""
    return {
        "name": "MedSAM",
        "repo": "https://github.com/bowang-lab/MedSAM",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEDSAM_AVAILABLE,
        "load_error": _MEDSAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_medsam_available",
            "medsam_memory_add",
            "medsam_memory_search",
        ],
    }


__all__ = [
    "is_medsam_available",
    "medsam_memory_add",
    "medsam_memory_search",
    "medsam_get_info",
]

if _MEDSAM_AVAILABLE:
    _logger.info("MedSAM adapter configured")
else:
    _logger.debug("MedSAM adapter not configured")
