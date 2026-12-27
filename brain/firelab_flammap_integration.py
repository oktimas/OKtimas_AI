"""firelab/flammap integration for OKTIMAS.

firelab/flammap (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/firelab/flammap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FIRELAB_FLAMMAP_URL',)
_FIRELAB_FLAMMAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIRELAB_FLAMMAP_ENDPOINT = _val
        break
_FIRELAB_FLAMMAP_AVAILABLE = bool(_FIRELAB_FLAMMAP_ENDPOINT)
_FIRELAB_FLAMMAP_IMPORT_ERROR = None if _FIRELAB_FLAMMAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the firelab/flammap adapter"
)


_logger = logging.getLogger("oktimas.firelab_flammap")


def is_firelab_flammap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIRELAB_FLAMMAP_AVAILABLE


def firelab_flammap_memory_add(text: str, namespace: str = "firelab_flammap") -> str:
    """Store a note in the OKTIMAS memory layer under the firelab/flammap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firelab_flammap_memory_search(query: str, namespace: str = "firelab_flammap", k: int = 3) -> list:
    """Search OKTIMAS memory for firelab/flammap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def firelab_flammap_get_info() -> dict:
    """Return firelab/flammap integration info for discovery/registry."""
    return {
        "name": "firelab/flammap",
        "repo": "https://github.com/firelab/flammap",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIRELAB_FLAMMAP_AVAILABLE,
        "load_error": _FIRELAB_FLAMMAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_firelab_flammap_available",
            "firelab_flammap_memory_add",
            "firelab_flammap_memory_search",
        ],
    }


__all__ = [
    "is_firelab_flammap_available",
    "firelab_flammap_memory_add",
    "firelab_flammap_memory_search",
    "firelab_flammap_get_info",
]

if _FIRELAB_FLAMMAP_AVAILABLE:
    _logger.info("firelab/flammap adapter configured")
else:
    _logger.debug("firelab/flammap adapter not configured")
