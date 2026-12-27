"""ScreenSpot-Pro integration for OKTIMAS.

ScreenSpot-Pro (unverified) [24] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/likaixin2000/ScreenSpot-Pro-GUI-Grounding

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCREENSPOT_PRO_URL',)
_SCREENSPOT_PRO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCREENSPOT_PRO_ENDPOINT = _val
        break
_SCREENSPOT_PRO_AVAILABLE = bool(_SCREENSPOT_PRO_ENDPOINT)
_SCREENSPOT_PRO_IMPORT_ERROR = None if _SCREENSPOT_PRO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ScreenSpot-Pro adapter"
)


_logger = logging.getLogger("oktimas.screenspot_pro")


def is_screenspot_pro_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCREENSPOT_PRO_AVAILABLE


def screenspot_pro_memory_add(text: str, namespace: str = "screenspot_pro") -> str:
    """Store a note in the OKTIMAS memory layer under the ScreenSpot-Pro namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def screenspot_pro_memory_search(query: str, namespace: str = "screenspot_pro", k: int = 3) -> list:
    """Search OKTIMAS memory for ScreenSpot-Pro notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def screenspot_pro_get_info() -> dict:
    """Return ScreenSpot-Pro integration info for discovery/registry."""
    return {
        "name": "ScreenSpot-Pro",
        "repo": "https://github.com/likaixin2000/ScreenSpot-Pro-GUI-Grounding",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCREENSPOT_PRO_AVAILABLE,
        "load_error": _SCREENSPOT_PRO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_screenspot_pro_available",
            "screenspot_pro_memory_add",
            "screenspot_pro_memory_search",
        ],
    }


__all__ = [
    "is_screenspot_pro_available",
    "screenspot_pro_memory_add",
    "screenspot_pro_memory_search",
    "screenspot_pro_get_info",
]

if _SCREENSPOT_PRO_AVAILABLE:
    _logger.info("ScreenSpot-Pro adapter configured")
else:
    _logger.debug("ScreenSpot-Pro adapter not configured")
