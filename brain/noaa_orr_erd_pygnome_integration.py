"""NOAA-ORR-ERD/PyGNOME integration for OKTIMAS.

NOAA-ORR-ERD/PyGNOME (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NOAA-ORR-ERD/PyGNOME

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOAA_ORR_ERD_PYGNOME_URL',)
_NOAA_ORR_ERD_PYGNOME_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOAA_ORR_ERD_PYGNOME_ENDPOINT = _val
        break
_NOAA_ORR_ERD_PYGNOME_AVAILABLE = bool(_NOAA_ORR_ERD_PYGNOME_ENDPOINT)
_NOAA_ORR_ERD_PYGNOME_IMPORT_ERROR = None if _NOAA_ORR_ERD_PYGNOME_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NOAA-ORR-ERD/PyGNOME adapter"
)


_logger = logging.getLogger("oktimas.noaa_orr_erd_pygnome")


def is_noaa_orr_erd_pygnome_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOAA_ORR_ERD_PYGNOME_AVAILABLE


def noaa_orr_erd_pygnome_memory_add(text: str, namespace: str = "noaa_orr_erd_pygnome") -> str:
    """Store a note in the OKTIMAS memory layer under the NOAA-ORR-ERD/PyGNOME namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def noaa_orr_erd_pygnome_memory_search(query: str, namespace: str = "noaa_orr_erd_pygnome", k: int = 3) -> list:
    """Search OKTIMAS memory for NOAA-ORR-ERD/PyGNOME notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def noaa_orr_erd_pygnome_get_info() -> dict:
    """Return NOAA-ORR-ERD/PyGNOME integration info for discovery/registry."""
    return {
        "name": "NOAA-ORR-ERD/PyGNOME",
        "repo": "https://github.com/NOAA-ORR-ERD/PyGNOME",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOAA_ORR_ERD_PYGNOME_AVAILABLE,
        "load_error": _NOAA_ORR_ERD_PYGNOME_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_noaa_orr_erd_pygnome_available",
            "noaa_orr_erd_pygnome_memory_add",
            "noaa_orr_erd_pygnome_memory_search",
        ],
    }


__all__ = [
    "is_noaa_orr_erd_pygnome_available",
    "noaa_orr_erd_pygnome_memory_add",
    "noaa_orr_erd_pygnome_memory_search",
    "noaa_orr_erd_pygnome_get_info",
]

if _NOAA_ORR_ERD_PYGNOME_AVAILABLE:
    _logger.info("NOAA-ORR-ERD/PyGNOME adapter configured")
else:
    _logger.debug("NOAA-ORR-ERD/PyGNOME adapter not configured")
