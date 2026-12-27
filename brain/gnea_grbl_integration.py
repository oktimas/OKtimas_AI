"""gnea/grbl integration for OKTIMAS.

gnea/grbl (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gnea/grbl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GNEA_GRBL_URL',)
_GNEA_GRBL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GNEA_GRBL_ENDPOINT = _val
        break
_GNEA_GRBL_AVAILABLE = bool(_GNEA_GRBL_ENDPOINT)
_GNEA_GRBL_IMPORT_ERROR = None if _GNEA_GRBL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gnea/grbl adapter"
)


_logger = logging.getLogger("oktimas.gnea_grbl")


def is_gnea_grbl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GNEA_GRBL_AVAILABLE


def gnea_grbl_memory_add(text: str, namespace: str = "gnea_grbl") -> str:
    """Store a note in the OKTIMAS memory layer under the gnea/grbl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gnea_grbl_memory_search(query: str, namespace: str = "gnea_grbl", k: int = 3) -> list:
    """Search OKTIMAS memory for gnea/grbl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gnea_grbl_get_info() -> dict:
    """Return gnea/grbl integration info for discovery/registry."""
    return {
        "name": "gnea/grbl",
        "repo": "https://github.com/gnea/grbl",
        "license": "unverified",
        "kind": "adapter",
        "available": _GNEA_GRBL_AVAILABLE,
        "load_error": _GNEA_GRBL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gnea_grbl_available",
            "gnea_grbl_memory_add",
            "gnea_grbl_memory_search",
        ],
    }


__all__ = [
    "is_gnea_grbl_available",
    "gnea_grbl_memory_add",
    "gnea_grbl_memory_search",
    "gnea_grbl_get_info",
]

if _GNEA_GRBL_AVAILABLE:
    _logger.info("gnea/grbl adapter configured")
else:
    _logger.debug("gnea/grbl adapter not configured")
