"""OpenTreeOfLife/otcetera integration for OKTIMAS.

OpenTreeOfLife/otcetera (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenTreeOfLife/otcetera

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENTREEOFLIFE_OTCETERA_URL',)
_OPENTREEOFLIFE_OTCETERA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENTREEOFLIFE_OTCETERA_ENDPOINT = _val
        break
_OPENTREEOFLIFE_OTCETERA_AVAILABLE = bool(_OPENTREEOFLIFE_OTCETERA_ENDPOINT)
_OPENTREEOFLIFE_OTCETERA_IMPORT_ERROR = None if _OPENTREEOFLIFE_OTCETERA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenTreeOfLife/otcetera adapter"
)


_logger = logging.getLogger("oktimas.opentreeoflife_otcetera")


def is_opentreeoflife_otcetera_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENTREEOFLIFE_OTCETERA_AVAILABLE


def opentreeoflife_otcetera_memory_add(text: str, namespace: str = "opentreeoflife_otcetera") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenTreeOfLife/otcetera namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opentreeoflife_otcetera_memory_search(query: str, namespace: str = "opentreeoflife_otcetera", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenTreeOfLife/otcetera notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opentreeoflife_otcetera_get_info() -> dict:
    """Return OpenTreeOfLife/otcetera integration info for discovery/registry."""
    return {
        "name": "OpenTreeOfLife/otcetera",
        "repo": "https://github.com/OpenTreeOfLife/otcetera",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENTREEOFLIFE_OTCETERA_AVAILABLE,
        "load_error": _OPENTREEOFLIFE_OTCETERA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opentreeoflife_otcetera_available",
            "opentreeoflife_otcetera_memory_add",
            "opentreeoflife_otcetera_memory_search",
        ],
    }


__all__ = [
    "is_opentreeoflife_otcetera_available",
    "opentreeoflife_otcetera_memory_add",
    "opentreeoflife_otcetera_memory_search",
    "opentreeoflife_otcetera_get_info",
]

if _OPENTREEOFLIFE_OTCETERA_AVAILABLE:
    _logger.info("OpenTreeOfLife/otcetera adapter configured")
else:
    _logger.debug("OpenTreeOfLife/otcetera adapter not configured")
