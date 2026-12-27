"""OpenLore integration for OKTIMAS.

OpenLore (Apache-2.0) [21] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aakarim/OpenLore

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENLORE_URL',)
_OPENLORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENLORE_ENDPOINT = _val
        break
_OPENLORE_AVAILABLE = bool(_OPENLORE_ENDPOINT)
_OPENLORE_IMPORT_ERROR = None if _OPENLORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenLore adapter"
)


_logger = logging.getLogger("oktimas.openlore")


def is_openlore_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENLORE_AVAILABLE


def openlore_memory_add(text: str, namespace: str = "openlore") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenLore namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openlore_memory_search(query: str, namespace: str = "openlore", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenLore notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openlore_get_info() -> dict:
    """Return OpenLore integration info for discovery/registry."""
    return {
        "name": "OpenLore",
        "repo": "https://github.com/aakarim/OpenLore",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _OPENLORE_AVAILABLE,
        "load_error": _OPENLORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openlore_available",
            "openlore_memory_add",
            "openlore_memory_search",
        ],
    }


__all__ = [
    "is_openlore_available",
    "openlore_memory_add",
    "openlore_memory_search",
    "openlore_get_info",
]

if _OPENLORE_AVAILABLE:
    _logger.info("OpenLore adapter configured")
else:
    _logger.debug("OpenLore adapter not configured")
