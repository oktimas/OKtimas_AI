"""vlachoudis/bCNC integration for OKTIMAS.

vlachoudis/bCNC (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vlachoudis/bCNC

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VLACHOUDIS_BCNC_URL',)
_VLACHOUDIS_BCNC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VLACHOUDIS_BCNC_ENDPOINT = _val
        break
_VLACHOUDIS_BCNC_AVAILABLE = bool(_VLACHOUDIS_BCNC_ENDPOINT)
_VLACHOUDIS_BCNC_IMPORT_ERROR = None if _VLACHOUDIS_BCNC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vlachoudis/bCNC adapter"
)


_logger = logging.getLogger("oktimas.vlachoudis_bcnc")


def is_vlachoudis_bcnc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VLACHOUDIS_BCNC_AVAILABLE


def vlachoudis_bcnc_memory_add(text: str, namespace: str = "vlachoudis_bcnc") -> str:
    """Store a note in the OKTIMAS memory layer under the vlachoudis/bCNC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vlachoudis_bcnc_memory_search(query: str, namespace: str = "vlachoudis_bcnc", k: int = 3) -> list:
    """Search OKTIMAS memory for vlachoudis/bCNC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vlachoudis_bcnc_get_info() -> dict:
    """Return vlachoudis/bCNC integration info for discovery/registry."""
    return {
        "name": "vlachoudis/bCNC",
        "repo": "https://github.com/vlachoudis/bCNC",
        "license": "unverified",
        "kind": "adapter",
        "available": _VLACHOUDIS_BCNC_AVAILABLE,
        "load_error": _VLACHOUDIS_BCNC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vlachoudis_bcnc_available",
            "vlachoudis_bcnc_memory_add",
            "vlachoudis_bcnc_memory_search",
        ],
    }


__all__ = [
    "is_vlachoudis_bcnc_available",
    "vlachoudis_bcnc_memory_add",
    "vlachoudis_bcnc_memory_search",
    "vlachoudis_bcnc_get_info",
]

if _VLACHOUDIS_BCNC_AVAILABLE:
    _logger.info("vlachoudis/bCNC adapter configured")
else:
    _logger.debug("vlachoudis/bCNC adapter not configured")
