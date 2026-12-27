"""openwfm/WRF-SFIRE integration for OKTIMAS.

openwfm/WRF-SFIRE (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openwfm/WRF-SFIRE

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENWFM_WRF_SFIRE_URL',)
_OPENWFM_WRF_SFIRE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENWFM_WRF_SFIRE_ENDPOINT = _val
        break
_OPENWFM_WRF_SFIRE_AVAILABLE = bool(_OPENWFM_WRF_SFIRE_ENDPOINT)
_OPENWFM_WRF_SFIRE_IMPORT_ERROR = None if _OPENWFM_WRF_SFIRE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openwfm/WRF-SFIRE adapter"
)


_logger = logging.getLogger("oktimas.openwfm_wrf_sfire")


def is_openwfm_wrf_sfire_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENWFM_WRF_SFIRE_AVAILABLE


def openwfm_wrf_sfire_memory_add(text: str, namespace: str = "openwfm_wrf_sfire") -> str:
    """Store a note in the OKTIMAS memory layer under the openwfm/WRF-SFIRE namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openwfm_wrf_sfire_memory_search(query: str, namespace: str = "openwfm_wrf_sfire", k: int = 3) -> list:
    """Search OKTIMAS memory for openwfm/WRF-SFIRE notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openwfm_wrf_sfire_get_info() -> dict:
    """Return openwfm/WRF-SFIRE integration info for discovery/registry."""
    return {
        "name": "openwfm/WRF-SFIRE",
        "repo": "https://github.com/openwfm/WRF-SFIRE",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENWFM_WRF_SFIRE_AVAILABLE,
        "load_error": _OPENWFM_WRF_SFIRE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openwfm_wrf_sfire_available",
            "openwfm_wrf_sfire_memory_add",
            "openwfm_wrf_sfire_memory_search",
        ],
    }


__all__ = [
    "is_openwfm_wrf_sfire_available",
    "openwfm_wrf_sfire_memory_add",
    "openwfm_wrf_sfire_memory_search",
    "openwfm_wrf_sfire_get_info",
]

if _OPENWFM_WRF_SFIRE_AVAILABLE:
    _logger.info("openwfm/WRF-SFIRE adapter configured")
else:
    _logger.debug("openwfm/WRF-SFIRE adapter not configured")
