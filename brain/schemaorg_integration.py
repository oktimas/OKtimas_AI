"""schemaorg/schemaorg integration for OKTIMAS.

schemaorg/schemaorg (Apache-2.0) [1656] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/schemaorg/schemaorg

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCHEMAORG_URL',)
_SCHEMAORG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCHEMAORG_ENDPOINT = _val
        break
_SCHEMAORG_AVAILABLE = bool(_SCHEMAORG_ENDPOINT)
_SCHEMAORG_IMPORT_ERROR = None if _SCHEMAORG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the schemaorg/schemaorg adapter"
)


_logger = logging.getLogger("oktimas.schemaorg")


def is_schemaorg_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCHEMAORG_AVAILABLE


def schemaorg_memory_add(text: str, namespace: str = "schemaorg") -> str:
    """Store a note in the OKTIMAS memory layer under the schemaorg/schemaorg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def schemaorg_memory_search(query: str, namespace: str = "schemaorg", k: int = 3) -> list:
    """Search OKTIMAS memory for schemaorg/schemaorg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def schemaorg_get_info() -> dict:
    """Return schemaorg/schemaorg integration info for discovery/registry."""
    return {
        "name": "schemaorg/schemaorg",
        "repo": "https://github.com/schemaorg/schemaorg",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SCHEMAORG_AVAILABLE,
        "load_error": _SCHEMAORG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_schemaorg_available",
            "schemaorg_memory_add",
            "schemaorg_memory_search",
        ],
    }


__all__ = [
    "is_schemaorg_available",
    "schemaorg_memory_add",
    "schemaorg_memory_search",
    "schemaorg_get_info",
]

if _SCHEMAORG_AVAILABLE:
    _logger.info("schemaorg/schemaorg adapter configured")
else:
    _logger.debug("schemaorg/schemaorg adapter not configured")
