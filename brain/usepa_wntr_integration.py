"""USEPA/WNTR integration for OKTIMAS.

USEPA/WNTR (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/USEPA/WNTR

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('USEPA_WNTR_URL',)
_USEPA_WNTR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _USEPA_WNTR_ENDPOINT = _val
        break
_USEPA_WNTR_AVAILABLE = bool(_USEPA_WNTR_ENDPOINT)
_USEPA_WNTR_IMPORT_ERROR = None if _USEPA_WNTR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the USEPA/WNTR adapter"
)


_logger = logging.getLogger("oktimas.usepa_wntr")


def is_usepa_wntr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _USEPA_WNTR_AVAILABLE


def usepa_wntr_memory_add(text: str, namespace: str = "usepa_wntr") -> str:
    """Store a note in the OKTIMAS memory layer under the USEPA/WNTR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def usepa_wntr_memory_search(query: str, namespace: str = "usepa_wntr", k: int = 3) -> list:
    """Search OKTIMAS memory for USEPA/WNTR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def usepa_wntr_get_info() -> dict:
    """Return USEPA/WNTR integration info for discovery/registry."""
    return {
        "name": "USEPA/WNTR",
        "repo": "https://github.com/USEPA/WNTR",
        "license": "unverified",
        "kind": "adapter",
        "available": _USEPA_WNTR_AVAILABLE,
        "load_error": _USEPA_WNTR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_usepa_wntr_available",
            "usepa_wntr_memory_add",
            "usepa_wntr_memory_search",
        ],
    }


__all__ = [
    "is_usepa_wntr_available",
    "usepa_wntr_memory_add",
    "usepa_wntr_memory_search",
    "usepa_wntr_get_info",
]

if _USEPA_WNTR_AVAILABLE:
    _logger.info("USEPA/WNTR adapter configured")
else:
    _logger.debug("USEPA/WNTR adapter not configured")
