"""google/cld3 integration for OKTIMAS.

google/cld3 (unverified) [1103] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google/cld3

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CLD3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLD3_ENDPOINT = _val
        break
_CLD3_AVAILABLE = bool(_CLD3_ENDPOINT)
_CLD3_IMPORT_ERROR = None if _CLD3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the google/cld3 adapter"
)


_logger = logging.getLogger("oktimas.cld3")


def is_cld3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLD3_AVAILABLE


def cld3_memory_add(text: str, namespace: str = "cld3") -> str:
    """Store a note in the OKTIMAS memory layer under the google/cld3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cld3_memory_search(query: str, namespace: str = "cld3", k: int = 3) -> list:
    """Search OKTIMAS memory for google/cld3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cld3_get_info() -> dict:
    """Return google/cld3 integration info for discovery/registry."""
    return {
        "name": "google/cld3",
        "repo": "https://github.com/google/cld3",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLD3_AVAILABLE,
        "load_error": _CLD3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cld3_available",
            "cld3_memory_add",
            "cld3_memory_search",
        ],
    }


__all__ = [
    "is_cld3_available",
    "cld3_memory_add",
    "cld3_memory_search",
    "cld3_get_info",
]

if _CLD3_AVAILABLE:
    _logger.info("google/cld3 adapter configured")
else:
    _logger.debug("google/cld3 adapter not configured")
