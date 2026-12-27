"""UW-Hydro/VIC integration for OKTIMAS.

UW-Hydro/VIC (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/uw-hydro/vic

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UW_HYDRO_VIC_URL',)
_UW_HYDRO_VIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UW_HYDRO_VIC_ENDPOINT = _val
        break
_UW_HYDRO_VIC_AVAILABLE = bool(_UW_HYDRO_VIC_ENDPOINT)
_UW_HYDRO_VIC_IMPORT_ERROR = None if _UW_HYDRO_VIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the UW-Hydro/VIC adapter"
)


_logger = logging.getLogger("oktimas.uw_hydro_vic")


def is_uw_hydro_vic_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UW_HYDRO_VIC_AVAILABLE


def uw_hydro_vic_memory_add(text: str, namespace: str = "uw_hydro_vic") -> str:
    """Store a note in the OKTIMAS memory layer under the UW-Hydro/VIC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uw_hydro_vic_memory_search(query: str, namespace: str = "uw_hydro_vic", k: int = 3) -> list:
    """Search OKTIMAS memory for UW-Hydro/VIC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uw_hydro_vic_get_info() -> dict:
    """Return UW-Hydro/VIC integration info for discovery/registry."""
    return {
        "name": "UW-Hydro/VIC",
        "repo": "https://github.com/uw-hydro/vic",
        "license": "unverified",
        "kind": "adapter",
        "available": _UW_HYDRO_VIC_AVAILABLE,
        "load_error": _UW_HYDRO_VIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_uw_hydro_vic_available",
            "uw_hydro_vic_memory_add",
            "uw_hydro_vic_memory_search",
        ],
    }


__all__ = [
    "is_uw_hydro_vic_available",
    "uw_hydro_vic_memory_add",
    "uw_hydro_vic_memory_search",
    "uw_hydro_vic_get_info",
]

if _UW_HYDRO_VIC_AVAILABLE:
    _logger.info("UW-Hydro/VIC adapter configured")
else:
    _logger.debug("UW-Hydro/VIC adapter not configured")
