"""SU2 integration for OKTIMAS.

SU2 (unverified) [883] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/su2code/SU2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SU2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SU2_ENDPOINT = _val
        break
_SU2_AVAILABLE = bool(_SU2_ENDPOINT)
_SU2_IMPORT_ERROR = None if _SU2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SU2 adapter"
)


_logger = logging.getLogger("oktimas.su2")


def is_su2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SU2_AVAILABLE


def su2_memory_add(text: str, namespace: str = "su2") -> str:
    """Store a note in the OKTIMAS memory layer under the SU2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def su2_memory_search(query: str, namespace: str = "su2", k: int = 3) -> list:
    """Search OKTIMAS memory for SU2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def su2_get_info() -> dict:
    """Return SU2 integration info for discovery/registry."""
    return {
        "name": "SU2",
        "repo": "https://github.com/su2code/SU2",
        "license": "unverified",
        "kind": "adapter",
        "available": _SU2_AVAILABLE,
        "load_error": _SU2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_su2_available",
            "su2_memory_add",
            "su2_memory_search",
        ],
    }


__all__ = [
    "is_su2_available",
    "su2_memory_add",
    "su2_memory_search",
    "su2_get_info",
]

if _SU2_AVAILABLE:
    _logger.info("SU2 adapter configured")
else:
    _logger.debug("SU2 adapter not configured")
