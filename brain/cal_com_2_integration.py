"""Cal.com integration for OKTIMAS.

Cal.com (unverified) [1158] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/calcom/cal.diy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CAL_COM_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAL_COM_2_ENDPOINT = _val
        break
_CAL_COM_2_AVAILABLE = bool(_CAL_COM_2_ENDPOINT)
_CAL_COM_2_IMPORT_ERROR = None if _CAL_COM_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cal.com adapter"
)


_logger = logging.getLogger("oktimas.cal_com_2")


def is_cal_com_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAL_COM_2_AVAILABLE


def cal_com_2_memory_add(text: str, namespace: str = "cal_com_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Cal.com namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cal_com_2_memory_search(query: str, namespace: str = "cal_com_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Cal.com notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cal_com_2_get_info() -> dict:
    """Return Cal.com integration info for discovery/registry."""
    return {
        "name": "Cal.com",
        "repo": "https://github.com/calcom/cal.diy",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAL_COM_2_AVAILABLE,
        "load_error": _CAL_COM_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cal_com_2_available",
            "cal_com_2_memory_add",
            "cal_com_2_memory_search",
        ],
    }


__all__ = [
    "is_cal_com_2_available",
    "cal_com_2_memory_add",
    "cal_com_2_memory_search",
    "cal_com_2_get_info",
]

if _CAL_COM_2_AVAILABLE:
    _logger.info("Cal.com adapter configured")
else:
    _logger.debug("Cal.com adapter not configured")
