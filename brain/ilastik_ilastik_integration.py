"""ilastik/ilastik integration for OKTIMAS.

ilastik/ilastik (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ilastik/ilastik

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ILASTIK_ILASTIK_URL',)
_ILASTIK_ILASTIK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ILASTIK_ILASTIK_ENDPOINT = _val
        break
_ILASTIK_ILASTIK_AVAILABLE = bool(_ILASTIK_ILASTIK_ENDPOINT)
_ILASTIK_ILASTIK_IMPORT_ERROR = None if _ILASTIK_ILASTIK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ilastik/ilastik adapter"
)


_logger = logging.getLogger("oktimas.ilastik_ilastik")


def is_ilastik_ilastik_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ILASTIK_ILASTIK_AVAILABLE


def ilastik_ilastik_memory_add(text: str, namespace: str = "ilastik_ilastik") -> str:
    """Store a note in the OKTIMAS memory layer under the ilastik/ilastik namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ilastik_ilastik_memory_search(query: str, namespace: str = "ilastik_ilastik", k: int = 3) -> list:
    """Search OKTIMAS memory for ilastik/ilastik notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ilastik_ilastik_get_info() -> dict:
    """Return ilastik/ilastik integration info for discovery/registry."""
    return {
        "name": "ilastik/ilastik",
        "repo": "https://github.com/ilastik/ilastik",
        "license": "unverified",
        "kind": "adapter",
        "available": _ILASTIK_ILASTIK_AVAILABLE,
        "load_error": _ILASTIK_ILASTIK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ilastik_ilastik_available",
            "ilastik_ilastik_memory_add",
            "ilastik_ilastik_memory_search",
        ],
    }


__all__ = [
    "is_ilastik_ilastik_available",
    "ilastik_ilastik_memory_add",
    "ilastik_ilastik_memory_search",
    "ilastik_ilastik_get_info",
]

if _ILASTIK_ILASTIK_AVAILABLE:
    _logger.info("ilastik/ilastik adapter configured")
else:
    _logger.debug("ilastik/ilastik adapter not configured")
