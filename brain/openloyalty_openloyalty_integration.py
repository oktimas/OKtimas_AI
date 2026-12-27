"""OpenLoyalty/OpenLoyalty integration for OKTIMAS.

OpenLoyalty/OpenLoyalty (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenLoyalty/OpenLoyalty

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENLOYALTY_OPENLOYALTY_URL',)
_OPENLOYALTY_OPENLOYALTY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENLOYALTY_OPENLOYALTY_ENDPOINT = _val
        break
_OPENLOYALTY_OPENLOYALTY_AVAILABLE = bool(_OPENLOYALTY_OPENLOYALTY_ENDPOINT)
_OPENLOYALTY_OPENLOYALTY_IMPORT_ERROR = None if _OPENLOYALTY_OPENLOYALTY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenLoyalty/OpenLoyalty adapter"
)


_logger = logging.getLogger("oktimas.openloyalty_openloyalty")


def is_openloyalty_openloyalty_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENLOYALTY_OPENLOYALTY_AVAILABLE


def openloyalty_openloyalty_memory_add(text: str, namespace: str = "openloyalty_openloyalty") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenLoyalty/OpenLoyalty namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openloyalty_openloyalty_memory_search(query: str, namespace: str = "openloyalty_openloyalty", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenLoyalty/OpenLoyalty notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openloyalty_openloyalty_get_info() -> dict:
    """Return OpenLoyalty/OpenLoyalty integration info for discovery/registry."""
    return {
        "name": "OpenLoyalty/OpenLoyalty",
        "repo": "https://github.com/OpenLoyalty/OpenLoyalty",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENLOYALTY_OPENLOYALTY_AVAILABLE,
        "load_error": _OPENLOYALTY_OPENLOYALTY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openloyalty_openloyalty_available",
            "openloyalty_openloyalty_memory_add",
            "openloyalty_openloyalty_memory_search",
        ],
    }


__all__ = [
    "is_openloyalty_openloyalty_available",
    "openloyalty_openloyalty_memory_add",
    "openloyalty_openloyalty_memory_search",
    "openloyalty_openloyalty_get_info",
]

if _OPENLOYALTY_OPENLOYALTY_AVAILABLE:
    _logger.info("OpenLoyalty/OpenLoyalty adapter configured")
else:
    _logger.debug("OpenLoyalty/OpenLoyalty adapter not configured")
