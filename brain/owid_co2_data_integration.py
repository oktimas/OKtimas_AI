"""owid/co2-data integration for OKTIMAS.

owid/co2-data (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/owid/co2-data

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OWID_CO2_DATA_URL',)
_OWID_CO2_DATA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OWID_CO2_DATA_ENDPOINT = _val
        break
_OWID_CO2_DATA_AVAILABLE = bool(_OWID_CO2_DATA_ENDPOINT)
_OWID_CO2_DATA_IMPORT_ERROR = None if _OWID_CO2_DATA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the owid/co2-data adapter"
)


_logger = logging.getLogger("oktimas.owid_co2_data")


def is_owid_co2_data_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OWID_CO2_DATA_AVAILABLE


def owid_co2_data_memory_add(text: str, namespace: str = "owid_co2_data") -> str:
    """Store a note in the OKTIMAS memory layer under the owid/co2-data namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def owid_co2_data_memory_search(query: str, namespace: str = "owid_co2_data", k: int = 3) -> list:
    """Search OKTIMAS memory for owid/co2-data notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def owid_co2_data_get_info() -> dict:
    """Return owid/co2-data integration info for discovery/registry."""
    return {
        "name": "owid/co2-data",
        "repo": "https://github.com/owid/co2-data",
        "license": "unverified",
        "kind": "adapter",
        "available": _OWID_CO2_DATA_AVAILABLE,
        "load_error": _OWID_CO2_DATA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_owid_co2_data_available",
            "owid_co2_data_memory_add",
            "owid_co2_data_memory_search",
        ],
    }


__all__ = [
    "is_owid_co2_data_available",
    "owid_co2_data_memory_add",
    "owid_co2_data_memory_search",
    "owid_co2_data_get_info",
]

if _OWID_CO2_DATA_AVAILABLE:
    _logger.info("owid/co2-data adapter configured")
else:
    _logger.debug("owid/co2-data adapter not configured")
