"""synthorg integration for OKTIMAS.

synthorg (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aureliolo/synthorg

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SYNTHORG_URL',)
_SYNTHORG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SYNTHORG_ENDPOINT = _val
        break
_SYNTHORG_AVAILABLE = bool(_SYNTHORG_ENDPOINT)
_SYNTHORG_IMPORT_ERROR = None if _SYNTHORG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the synthorg adapter"
)


_logger = logging.getLogger("oktimas.synthorg")


def is_synthorg_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SYNTHORG_AVAILABLE


def synthorg_memory_add(text: str, namespace: str = "synthorg") -> str:
    """Store a note in the OKTIMAS memory layer under the synthorg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def synthorg_memory_search(query: str, namespace: str = "synthorg", k: int = 3) -> list:
    """Search OKTIMAS memory for synthorg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def synthorg_get_info() -> dict:
    """Return synthorg integration info for discovery/registry."""
    return {
        "name": "synthorg",
        "repo": "https://github.com/aureliolo/synthorg",
        "license": "unverified",
        "kind": "adapter",
        "available": _SYNTHORG_AVAILABLE,
        "load_error": _SYNTHORG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_synthorg_available",
            "synthorg_memory_add",
            "synthorg_memory_search",
        ],
    }


__all__ = [
    "is_synthorg_available",
    "synthorg_memory_add",
    "synthorg_memory_search",
    "synthorg_get_info",
]

if _SYNTHORG_AVAILABLE:
    _logger.info("synthorg adapter configured")
else:
    _logger.debug("synthorg adapter not configured")
