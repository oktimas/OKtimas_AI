"""Deltares/SFINCS integration for OKTIMAS.

Deltares/SFINCS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Deltares/SFINCS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DELTARES_SFINCS_URL',)
_DELTARES_SFINCS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DELTARES_SFINCS_ENDPOINT = _val
        break
_DELTARES_SFINCS_AVAILABLE = bool(_DELTARES_SFINCS_ENDPOINT)
_DELTARES_SFINCS_IMPORT_ERROR = None if _DELTARES_SFINCS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Deltares/SFINCS adapter"
)


_logger = logging.getLogger("oktimas.deltares_sfincs")


def is_deltares_sfincs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DELTARES_SFINCS_AVAILABLE


def deltares_sfincs_memory_add(text: str, namespace: str = "deltares_sfincs") -> str:
    """Store a note in the OKTIMAS memory layer under the Deltares/SFINCS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deltares_sfincs_memory_search(query: str, namespace: str = "deltares_sfincs", k: int = 3) -> list:
    """Search OKTIMAS memory for Deltares/SFINCS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deltares_sfincs_get_info() -> dict:
    """Return Deltares/SFINCS integration info for discovery/registry."""
    return {
        "name": "Deltares/SFINCS",
        "repo": "https://github.com/Deltares/SFINCS",
        "license": "unverified",
        "kind": "adapter",
        "available": _DELTARES_SFINCS_AVAILABLE,
        "load_error": _DELTARES_SFINCS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deltares_sfincs_available",
            "deltares_sfincs_memory_add",
            "deltares_sfincs_memory_search",
        ],
    }


__all__ = [
    "is_deltares_sfincs_available",
    "deltares_sfincs_memory_add",
    "deltares_sfincs_memory_search",
    "deltares_sfincs_get_info",
]

if _DELTARES_SFINCS_AVAILABLE:
    _logger.info("Deltares/SFINCS adapter configured")
else:
    _logger.debug("Deltares/SFINCS adapter not configured")
