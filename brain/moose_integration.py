"""MOOSE integration for OKTIMAS.

MOOSE (unverified) [886] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/idaholab/moose

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MOOSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOOSE_ENDPOINT = _val
        break
_MOOSE_AVAILABLE = bool(_MOOSE_ENDPOINT)
_MOOSE_IMPORT_ERROR = None if _MOOSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MOOSE adapter"
)


_logger = logging.getLogger("oktimas.moose")


def is_moose_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOOSE_AVAILABLE


def moose_memory_add(text: str, namespace: str = "moose") -> str:
    """Store a note in the OKTIMAS memory layer under the MOOSE namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def moose_memory_search(query: str, namespace: str = "moose", k: int = 3) -> list:
    """Search OKTIMAS memory for MOOSE notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def moose_get_info() -> dict:
    """Return MOOSE integration info for discovery/registry."""
    return {
        "name": "MOOSE",
        "repo": "https://github.com/idaholab/moose",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOOSE_AVAILABLE,
        "load_error": _MOOSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_moose_available",
            "moose_memory_add",
            "moose_memory_search",
        ],
    }


__all__ = [
    "is_moose_available",
    "moose_memory_add",
    "moose_memory_search",
    "moose_get_info",
]

if _MOOSE_AVAILABLE:
    _logger.info("MOOSE adapter configured")
else:
    _logger.debug("MOOSE adapter not configured")
