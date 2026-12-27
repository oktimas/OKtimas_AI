"""NOAA-GFDL/MOM6 integration for OKTIMAS.

NOAA-GFDL/MOM6 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NOAA-GFDL/MOM6

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOAA_GFDL_MOM6_URL',)
_NOAA_GFDL_MOM6_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOAA_GFDL_MOM6_ENDPOINT = _val
        break
_NOAA_GFDL_MOM6_AVAILABLE = bool(_NOAA_GFDL_MOM6_ENDPOINT)
_NOAA_GFDL_MOM6_IMPORT_ERROR = None if _NOAA_GFDL_MOM6_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NOAA-GFDL/MOM6 adapter"
)


_logger = logging.getLogger("oktimas.noaa_gfdl_mom6")


def is_noaa_gfdl_mom6_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOAA_GFDL_MOM6_AVAILABLE


def noaa_gfdl_mom6_memory_add(text: str, namespace: str = "noaa_gfdl_mom6") -> str:
    """Store a note in the OKTIMAS memory layer under the NOAA-GFDL/MOM6 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def noaa_gfdl_mom6_memory_search(query: str, namespace: str = "noaa_gfdl_mom6", k: int = 3) -> list:
    """Search OKTIMAS memory for NOAA-GFDL/MOM6 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def noaa_gfdl_mom6_get_info() -> dict:
    """Return NOAA-GFDL/MOM6 integration info for discovery/registry."""
    return {
        "name": "NOAA-GFDL/MOM6",
        "repo": "https://github.com/NOAA-GFDL/MOM6",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOAA_GFDL_MOM6_AVAILABLE,
        "load_error": _NOAA_GFDL_MOM6_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_noaa_gfdl_mom6_available",
            "noaa_gfdl_mom6_memory_add",
            "noaa_gfdl_mom6_memory_search",
        ],
    }


__all__ = [
    "is_noaa_gfdl_mom6_available",
    "noaa_gfdl_mom6_memory_add",
    "noaa_gfdl_mom6_memory_search",
    "noaa_gfdl_mom6_get_info",
]

if _NOAA_GFDL_MOM6_AVAILABLE:
    _logger.info("NOAA-GFDL/MOM6 adapter configured")
else:
    _logger.debug("NOAA-GFDL/MOM6 adapter not configured")
