"""mhashim6/Open-Hadith-Data integration for OKTIMAS.

mhashim6/Open-Hadith-Data (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mhashim6/Open-Hadith-Data

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MHASHIM6_OPEN_HADITH_DATA_URL',)
_MHASHIM6_OPEN_HADITH_DATA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MHASHIM6_OPEN_HADITH_DATA_ENDPOINT = _val
        break
_MHASHIM6_OPEN_HADITH_DATA_AVAILABLE = bool(_MHASHIM6_OPEN_HADITH_DATA_ENDPOINT)
_MHASHIM6_OPEN_HADITH_DATA_IMPORT_ERROR = None if _MHASHIM6_OPEN_HADITH_DATA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mhashim6/Open-Hadith-Data adapter"
)


_logger = logging.getLogger("oktimas.mhashim6_open_hadith_data")


def is_mhashim6_open_hadith_data_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MHASHIM6_OPEN_HADITH_DATA_AVAILABLE


def mhashim6_open_hadith_data_memory_add(text: str, namespace: str = "mhashim6_open_hadith_data") -> str:
    """Store a note in the OKTIMAS memory layer under the mhashim6/Open-Hadith-Data namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mhashim6_open_hadith_data_memory_search(query: str, namespace: str = "mhashim6_open_hadith_data", k: int = 3) -> list:
    """Search OKTIMAS memory for mhashim6/Open-Hadith-Data notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mhashim6_open_hadith_data_get_info() -> dict:
    """Return mhashim6/Open-Hadith-Data integration info for discovery/registry."""
    return {
        "name": "mhashim6/Open-Hadith-Data",
        "repo": "https://github.com/mhashim6/Open-Hadith-Data",
        "license": "unverified",
        "kind": "adapter",
        "available": _MHASHIM6_OPEN_HADITH_DATA_AVAILABLE,
        "load_error": _MHASHIM6_OPEN_HADITH_DATA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mhashim6_open_hadith_data_available",
            "mhashim6_open_hadith_data_memory_add",
            "mhashim6_open_hadith_data_memory_search",
        ],
    }


__all__ = [
    "is_mhashim6_open_hadith_data_available",
    "mhashim6_open_hadith_data_memory_add",
    "mhashim6_open_hadith_data_memory_search",
    "mhashim6_open_hadith_data_get_info",
]

if _MHASHIM6_OPEN_HADITH_DATA_AVAILABLE:
    _logger.info("mhashim6/Open-Hadith-Data adapter configured")
else:
    _logger.debug("mhashim6/Open-Hadith-Data adapter not configured")
