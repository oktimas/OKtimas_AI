"""WISDEM integration for OKTIMAS.

WISDEM (unverified) [825] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NLRWindSystems/WISDEM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WISDEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WISDEM_ENDPOINT = _val
        break
_WISDEM_AVAILABLE = bool(_WISDEM_ENDPOINT)
_WISDEM_IMPORT_ERROR = None if _WISDEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WISDEM adapter"
)


_logger = logging.getLogger("oktimas.wisdem")


def is_wisdem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WISDEM_AVAILABLE


def wisdem_memory_add(text: str, namespace: str = "wisdem") -> str:
    """Store a note in the OKTIMAS memory layer under the WISDEM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wisdem_memory_search(query: str, namespace: str = "wisdem", k: int = 3) -> list:
    """Search OKTIMAS memory for WISDEM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wisdem_get_info() -> dict:
    """Return WISDEM integration info for discovery/registry."""
    return {
        "name": "WISDEM",
        "repo": "https://github.com/NLRWindSystems/WISDEM",
        "license": "unverified",
        "kind": "adapter",
        "available": _WISDEM_AVAILABLE,
        "load_error": _WISDEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wisdem_available",
            "wisdem_memory_add",
            "wisdem_memory_search",
        ],
    }


__all__ = [
    "is_wisdem_available",
    "wisdem_memory_add",
    "wisdem_memory_search",
    "wisdem_get_info",
]

if _WISDEM_AVAILABLE:
    _logger.info("WISDEM adapter configured")
else:
    _logger.debug("WISDEM adapter not configured")
