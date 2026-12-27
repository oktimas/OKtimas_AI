"""openhie/openinfoman integration for OKTIMAS.

openhie/openinfoman (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openhie/openinfoman

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENHIE_OPENINFOMAN_URL',)
_OPENHIE_OPENINFOMAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENHIE_OPENINFOMAN_ENDPOINT = _val
        break
_OPENHIE_OPENINFOMAN_AVAILABLE = bool(_OPENHIE_OPENINFOMAN_ENDPOINT)
_OPENHIE_OPENINFOMAN_IMPORT_ERROR = None if _OPENHIE_OPENINFOMAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openhie/openinfoman adapter"
)


_logger = logging.getLogger("oktimas.openhie_openinfoman")


def is_openhie_openinfoman_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENHIE_OPENINFOMAN_AVAILABLE


def openhie_openinfoman_memory_add(text: str, namespace: str = "openhie_openinfoman") -> str:
    """Store a note in the OKTIMAS memory layer under the openhie/openinfoman namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openhie_openinfoman_memory_search(query: str, namespace: str = "openhie_openinfoman", k: int = 3) -> list:
    """Search OKTIMAS memory for openhie/openinfoman notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openhie_openinfoman_get_info() -> dict:
    """Return openhie/openinfoman integration info for discovery/registry."""
    return {
        "name": "openhie/openinfoman",
        "repo": "https://github.com/openhie/openinfoman",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENHIE_OPENINFOMAN_AVAILABLE,
        "load_error": _OPENHIE_OPENINFOMAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openhie_openinfoman_available",
            "openhie_openinfoman_memory_add",
            "openhie_openinfoman_memory_search",
        ],
    }


__all__ = [
    "is_openhie_openinfoman_available",
    "openhie_openinfoman_memory_add",
    "openhie_openinfoman_memory_search",
    "openhie_openinfoman_get_info",
]

if _OPENHIE_OPENINFOMAN_AVAILABLE:
    _logger.info("openhie/openinfoman adapter configured")
else:
    _logger.debug("openhie/openinfoman adapter not configured")
