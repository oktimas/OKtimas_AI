"""conductor integration for OKTIMAS.

conductor (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/conductor-oss/conductor

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CONDUCTOR_OSS_CONDUCTOR_URL',)
_CONDUCTOR_OSS_CONDUCTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONDUCTOR_OSS_CONDUCTOR_ENDPOINT = _val
        break
_CONDUCTOR_OSS_CONDUCTOR_AVAILABLE = bool(_CONDUCTOR_OSS_CONDUCTOR_ENDPOINT)
_CONDUCTOR_OSS_CONDUCTOR_IMPORT_ERROR = None if _CONDUCTOR_OSS_CONDUCTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the conductor adapter"
)


_logger = logging.getLogger("oktimas.conductor_oss_conductor")


def is_conductor_oss_conductor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONDUCTOR_OSS_CONDUCTOR_AVAILABLE


def conductor_oss_conductor_memory_add(text: str, namespace: str = "conductor_oss_conductor") -> str:
    """Store a note in the OKTIMAS memory layer under the conductor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def conductor_oss_conductor_memory_search(query: str, namespace: str = "conductor_oss_conductor", k: int = 3) -> list:
    """Search OKTIMAS memory for conductor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def conductor_oss_conductor_get_info() -> dict:
    """Return conductor integration info for discovery/registry."""
    return {
        "name": "conductor",
        "repo": "https://github.com/conductor-oss/conductor",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _CONDUCTOR_OSS_CONDUCTOR_AVAILABLE,
        "load_error": _CONDUCTOR_OSS_CONDUCTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_conductor_oss_conductor_available",
            "conductor_oss_conductor_memory_add",
            "conductor_oss_conductor_memory_search",
        ],
    }


__all__ = [
    "is_conductor_oss_conductor_available",
    "conductor_oss_conductor_memory_add",
    "conductor_oss_conductor_memory_search",
    "conductor_oss_conductor_get_info",
]

if _CONDUCTOR_OSS_CONDUCTOR_AVAILABLE:
    _logger.info("conductor adapter configured")
else:
    _logger.debug("conductor adapter not configured")
