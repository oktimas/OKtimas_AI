"""ivanskiy/TomatoBar integration for OKTIMAS.

ivanskiy/TomatoBar (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ivanskiy/TomatoBar

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IVANSKIY_TOMATOBAR_URL',)
_IVANSKIY_TOMATOBAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IVANSKIY_TOMATOBAR_ENDPOINT = _val
        break
_IVANSKIY_TOMATOBAR_AVAILABLE = bool(_IVANSKIY_TOMATOBAR_ENDPOINT)
_IVANSKIY_TOMATOBAR_IMPORT_ERROR = None if _IVANSKIY_TOMATOBAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ivanskiy/TomatoBar adapter"
)


_logger = logging.getLogger("oktimas.ivanskiy_tomatobar")


def is_ivanskiy_tomatobar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IVANSKIY_TOMATOBAR_AVAILABLE


def ivanskiy_tomatobar_memory_add(text: str, namespace: str = "ivanskiy_tomatobar") -> str:
    """Store a note in the OKTIMAS memory layer under the ivanskiy/TomatoBar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ivanskiy_tomatobar_memory_search(query: str, namespace: str = "ivanskiy_tomatobar", k: int = 3) -> list:
    """Search OKTIMAS memory for ivanskiy/TomatoBar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ivanskiy_tomatobar_get_info() -> dict:
    """Return ivanskiy/TomatoBar integration info for discovery/registry."""
    return {
        "name": "ivanskiy/TomatoBar",
        "repo": "https://github.com/ivanskiy/TomatoBar",
        "license": "unverified",
        "kind": "adapter",
        "available": _IVANSKIY_TOMATOBAR_AVAILABLE,
        "load_error": _IVANSKIY_TOMATOBAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ivanskiy_tomatobar_available",
            "ivanskiy_tomatobar_memory_add",
            "ivanskiy_tomatobar_memory_search",
        ],
    }


__all__ = [
    "is_ivanskiy_tomatobar_available",
    "ivanskiy_tomatobar_memory_add",
    "ivanskiy_tomatobar_memory_search",
    "ivanskiy_tomatobar_get_info",
]

if _IVANSKIY_TOMATOBAR_AVAILABLE:
    _logger.info("ivanskiy/TomatoBar adapter configured")
else:
    _logger.debug("ivanskiy/TomatoBar adapter not configured")
