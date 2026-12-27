"""5ire integration for OKTIMAS.

5ire (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nanbingxyz/5ire

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('R_5IRE_URL',)
_R_5IRE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _R_5IRE_ENDPOINT = _val
        break
_R_5IRE_AVAILABLE = bool(_R_5IRE_ENDPOINT)
_R_5IRE_IMPORT_ERROR = None if _R_5IRE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the 5ire adapter"
)


_logger = logging.getLogger("oktimas.r_5ire")


def is_r_5ire_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _R_5IRE_AVAILABLE


def r_5ire_memory_add(text: str, namespace: str = "r_5ire") -> str:
    """Store a note in the OKTIMAS memory layer under the 5ire namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def r_5ire_memory_search(query: str, namespace: str = "r_5ire", k: int = 3) -> list:
    """Search OKTIMAS memory for 5ire notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def r_5ire_get_info() -> dict:
    """Return 5ire integration info for discovery/registry."""
    return {
        "name": "5ire",
        "repo": "https://github.com/nanbingxyz/5ire",
        "license": "unverified",
        "kind": "adapter",
        "available": _R_5IRE_AVAILABLE,
        "load_error": _R_5IRE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_r_5ire_available",
            "r_5ire_memory_add",
            "r_5ire_memory_search",
        ],
    }


__all__ = [
    "is_r_5ire_available",
    "r_5ire_memory_add",
    "r_5ire_memory_search",
    "r_5ire_get_info",
]

if _R_5IRE_AVAILABLE:
    _logger.info("5ire adapter configured")
else:
    _logger.debug("5ire adapter not configured")
