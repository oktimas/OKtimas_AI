"""openwildfire/openwildfire integration for OKTIMAS.

openwildfire/openwildfire (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openwildfire/openwildfire

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENWILDFIRE_OPENWILDFIRE_URL',)
_OPENWILDFIRE_OPENWILDFIRE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENWILDFIRE_OPENWILDFIRE_ENDPOINT = _val
        break
_OPENWILDFIRE_OPENWILDFIRE_AVAILABLE = bool(_OPENWILDFIRE_OPENWILDFIRE_ENDPOINT)
_OPENWILDFIRE_OPENWILDFIRE_IMPORT_ERROR = None if _OPENWILDFIRE_OPENWILDFIRE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openwildfire/openwildfire adapter"
)


_logger = logging.getLogger("oktimas.openwildfire_openwildfire")


def is_openwildfire_openwildfire_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENWILDFIRE_OPENWILDFIRE_AVAILABLE


def openwildfire_openwildfire_memory_add(text: str, namespace: str = "openwildfire_openwildfire") -> str:
    """Store a note in the OKTIMAS memory layer under the openwildfire/openwildfire namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openwildfire_openwildfire_memory_search(query: str, namespace: str = "openwildfire_openwildfire", k: int = 3) -> list:
    """Search OKTIMAS memory for openwildfire/openwildfire notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openwildfire_openwildfire_get_info() -> dict:
    """Return openwildfire/openwildfire integration info for discovery/registry."""
    return {
        "name": "openwildfire/openwildfire",
        "repo": "https://github.com/openwildfire/openwildfire",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENWILDFIRE_OPENWILDFIRE_AVAILABLE,
        "load_error": _OPENWILDFIRE_OPENWILDFIRE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openwildfire_openwildfire_available",
            "openwildfire_openwildfire_memory_add",
            "openwildfire_openwildfire_memory_search",
        ],
    }


__all__ = [
    "is_openwildfire_openwildfire_available",
    "openwildfire_openwildfire_memory_add",
    "openwildfire_openwildfire_memory_search",
    "openwildfire_openwildfire_get_info",
]

if _OPENWILDFIRE_OPENWILDFIRE_AVAILABLE:
    _logger.info("openwildfire/openwildfire adapter configured")
else:
    _logger.debug("openwildfire/openwildfire adapter not configured")
