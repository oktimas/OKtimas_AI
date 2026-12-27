"""D-FINE integration for OKTIMAS.

D-FINE (unverified) [156] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Peterande/D-FINE

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('D_FINE_URL',)
_D_FINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _D_FINE_ENDPOINT = _val
        break
_D_FINE_AVAILABLE = bool(_D_FINE_ENDPOINT)
_D_FINE_IMPORT_ERROR = None if _D_FINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the D-FINE adapter"
)


_logger = logging.getLogger("oktimas.d_fine")


def is_d_fine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _D_FINE_AVAILABLE


def d_fine_memory_add(text: str, namespace: str = "d_fine") -> str:
    """Store a note in the OKTIMAS memory layer under the D-FINE namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def d_fine_memory_search(query: str, namespace: str = "d_fine", k: int = 3) -> list:
    """Search OKTIMAS memory for D-FINE notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def d_fine_get_info() -> dict:
    """Return D-FINE integration info for discovery/registry."""
    return {
        "name": "D-FINE",
        "repo": "https://github.com/Peterande/D-FINE",
        "license": "unverified",
        "kind": "adapter",
        "available": _D_FINE_AVAILABLE,
        "load_error": _D_FINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_d_fine_available",
            "d_fine_memory_add",
            "d_fine_memory_search",
        ],
    }


__all__ = [
    "is_d_fine_available",
    "d_fine_memory_add",
    "d_fine_memory_search",
    "d_fine_get_info",
]

if _D_FINE_AVAILABLE:
    _logger.info("D-FINE adapter configured")
else:
    _logger.debug("D-FINE adapter not configured")
