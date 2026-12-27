"""superplane integration for OKTIMAS.

superplane (NOASSERTION) [38] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/superplanehq/superplane

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUPERPLANE_URL',)
_SUPERPLANE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPERPLANE_ENDPOINT = _val
        break
_SUPERPLANE_AVAILABLE = bool(_SUPERPLANE_ENDPOINT)
_SUPERPLANE_IMPORT_ERROR = None if _SUPERPLANE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the superplane adapter"
)


_logger = logging.getLogger("oktimas.superplane")


def is_superplane_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPERPLANE_AVAILABLE


def superplane_memory_add(text: str, namespace: str = "superplane") -> str:
    """Store a note in the OKTIMAS memory layer under the superplane namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def superplane_memory_search(query: str, namespace: str = "superplane", k: int = 3) -> list:
    """Search OKTIMAS memory for superplane notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def superplane_get_info() -> dict:
    """Return superplane integration info for discovery/registry."""
    return {
        "name": "superplane",
        "repo": "https://github.com/superplanehq/superplane",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _SUPERPLANE_AVAILABLE,
        "load_error": _SUPERPLANE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_superplane_available",
            "superplane_memory_add",
            "superplane_memory_search",
        ],
    }


__all__ = [
    "is_superplane_available",
    "superplane_memory_add",
    "superplane_memory_search",
    "superplane_get_info",
]

if _SUPERPLANE_AVAILABLE:
    _logger.info("superplane adapter configured")
else:
    _logger.debug("superplane adapter not configured")
