"""helix integration for OKTIMAS.

helix (NOASSERTION) [147] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/helixml/helix

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HELIX_URL',)
_HELIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HELIX_ENDPOINT = _val
        break
_HELIX_AVAILABLE = bool(_HELIX_ENDPOINT)
_HELIX_IMPORT_ERROR = None if _HELIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the helix adapter"
)


_logger = logging.getLogger("oktimas.helix")


def is_helix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HELIX_AVAILABLE


def helix_memory_add(text: str, namespace: str = "helix") -> str:
    """Store a note in the OKTIMAS memory layer under the helix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def helix_memory_search(query: str, namespace: str = "helix", k: int = 3) -> list:
    """Search OKTIMAS memory for helix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def helix_get_info() -> dict:
    """Return helix integration info for discovery/registry."""
    return {
        "name": "helix",
        "repo": "https://github.com/helixml/helix",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _HELIX_AVAILABLE,
        "load_error": _HELIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_helix_available",
            "helix_memory_add",
            "helix_memory_search",
        ],
    }


__all__ = [
    "is_helix_available",
    "helix_memory_add",
    "helix_memory_search",
    "helix_get_info",
]

if _HELIX_AVAILABLE:
    _logger.info("helix adapter configured")
else:
    _logger.debug("helix adapter not configured")
