"""NOAA-EMC/WW3 integration for OKTIMAS.

NOAA-EMC/WW3 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NOAA-EMC/WW3

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOAA_EMC_WW3_URL',)
_NOAA_EMC_WW3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOAA_EMC_WW3_ENDPOINT = _val
        break
_NOAA_EMC_WW3_AVAILABLE = bool(_NOAA_EMC_WW3_ENDPOINT)
_NOAA_EMC_WW3_IMPORT_ERROR = None if _NOAA_EMC_WW3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NOAA-EMC/WW3 adapter"
)


_logger = logging.getLogger("oktimas.noaa_emc_ww3")


def is_noaa_emc_ww3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOAA_EMC_WW3_AVAILABLE


def noaa_emc_ww3_memory_add(text: str, namespace: str = "noaa_emc_ww3") -> str:
    """Store a note in the OKTIMAS memory layer under the NOAA-EMC/WW3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def noaa_emc_ww3_memory_search(query: str, namespace: str = "noaa_emc_ww3", k: int = 3) -> list:
    """Search OKTIMAS memory for NOAA-EMC/WW3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def noaa_emc_ww3_get_info() -> dict:
    """Return NOAA-EMC/WW3 integration info for discovery/registry."""
    return {
        "name": "NOAA-EMC/WW3",
        "repo": "https://github.com/NOAA-EMC/WW3",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOAA_EMC_WW3_AVAILABLE,
        "load_error": _NOAA_EMC_WW3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_noaa_emc_ww3_available",
            "noaa_emc_ww3_memory_add",
            "noaa_emc_ww3_memory_search",
        ],
    }


__all__ = [
    "is_noaa_emc_ww3_available",
    "noaa_emc_ww3_memory_add",
    "noaa_emc_ww3_memory_search",
    "noaa_emc_ww3_get_info",
]

if _NOAA_EMC_WW3_AVAILABLE:
    _logger.info("NOAA-EMC/WW3 adapter configured")
else:
    _logger.debug("NOAA-EMC/WW3 adapter not configured")
