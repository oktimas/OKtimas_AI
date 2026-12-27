"""GeniA integration for OKTIMAS.

GeniA (Apache-2.0) [35] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/genia-dev/GeniA

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GENIA_URL',)
_GENIA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENIA_ENDPOINT = _val
        break
_GENIA_AVAILABLE = bool(_GENIA_ENDPOINT)
_GENIA_IMPORT_ERROR = None if _GENIA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GeniA adapter"
)


_logger = logging.getLogger("oktimas.genia")


def is_genia_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENIA_AVAILABLE


def genia_memory_add(text: str, namespace: str = "genia") -> str:
    """Store a note in the OKTIMAS memory layer under the GeniA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def genia_memory_search(query: str, namespace: str = "genia", k: int = 3) -> list:
    """Search OKTIMAS memory for GeniA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def genia_get_info() -> dict:
    """Return GeniA integration info for discovery/registry."""
    return {
        "name": "GeniA",
        "repo": "https://github.com/genia-dev/GeniA",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _GENIA_AVAILABLE,
        "load_error": _GENIA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_genia_available",
            "genia_memory_add",
            "genia_memory_search",
        ],
    }


__all__ = [
    "is_genia_available",
    "genia_memory_add",
    "genia_memory_search",
    "genia_get_info",
]

if _GENIA_AVAILABLE:
    _logger.info("GeniA adapter configured")
else:
    _logger.debug("GeniA adapter not configured")
