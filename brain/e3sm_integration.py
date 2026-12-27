"""E3SM integration for OKTIMAS.

E3SM (unverified) [851] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/E3SM-Project/E3SM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_E3SM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _E3SM_ENDPOINT = _val
        break
_E3SM_AVAILABLE = bool(_E3SM_ENDPOINT)
_E3SM_IMPORT_ERROR = None if _E3SM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the E3SM adapter"
)


_logger = logging.getLogger("oktimas.e3sm")


def is_e3sm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _E3SM_AVAILABLE


def e3sm_memory_add(text: str, namespace: str = "e3sm") -> str:
    """Store a note in the OKTIMAS memory layer under the E3SM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def e3sm_memory_search(query: str, namespace: str = "e3sm", k: int = 3) -> list:
    """Search OKTIMAS memory for E3SM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def e3sm_get_info() -> dict:
    """Return E3SM integration info for discovery/registry."""
    return {
        "name": "E3SM",
        "repo": "https://github.com/E3SM-Project/E3SM",
        "license": "unverified",
        "kind": "adapter",
        "available": _E3SM_AVAILABLE,
        "load_error": _E3SM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_e3sm_available",
            "e3sm_memory_add",
            "e3sm_memory_search",
        ],
    }


__all__ = [
    "is_e3sm_available",
    "e3sm_memory_add",
    "e3sm_memory_search",
    "e3sm_get_info",
]

if _E3SM_AVAILABLE:
    _logger.info("E3SM adapter configured")
else:
    _logger.debug("E3SM adapter not configured")
