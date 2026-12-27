"""instant-ngp integration for OKTIMAS.

instant-ngp (unverified) [865] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVlabs/instant-ngp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_INSTANT_NGP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INSTANT_NGP_ENDPOINT = _val
        break
_INSTANT_NGP_AVAILABLE = bool(_INSTANT_NGP_ENDPOINT)
_INSTANT_NGP_IMPORT_ERROR = None if _INSTANT_NGP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the instant-ngp adapter"
)


_logger = logging.getLogger("oktimas.instant_ngp")


def is_instant_ngp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INSTANT_NGP_AVAILABLE


def instant_ngp_memory_add(text: str, namespace: str = "instant_ngp") -> str:
    """Store a note in the OKTIMAS memory layer under the instant-ngp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def instant_ngp_memory_search(query: str, namespace: str = "instant_ngp", k: int = 3) -> list:
    """Search OKTIMAS memory for instant-ngp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def instant_ngp_get_info() -> dict:
    """Return instant-ngp integration info for discovery/registry."""
    return {
        "name": "instant-ngp",
        "repo": "https://github.com/NVlabs/instant-ngp",
        "license": "unverified",
        "kind": "adapter",
        "available": _INSTANT_NGP_AVAILABLE,
        "load_error": _INSTANT_NGP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_instant_ngp_available",
            "instant_ngp_memory_add",
            "instant_ngp_memory_search",
        ],
    }


__all__ = [
    "is_instant_ngp_available",
    "instant_ngp_memory_add",
    "instant_ngp_memory_search",
    "instant_ngp_get_info",
]

if _INSTANT_NGP_AVAILABLE:
    _logger.info("instant-ngp adapter configured")
else:
    _logger.debug("instant-ngp adapter not configured")
