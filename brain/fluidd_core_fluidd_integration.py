"""fluidd-core/fluidd integration for OKTIMAS.

fluidd-core/fluidd (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fluidd-core/fluidd

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FLUIDD_CORE_FLUIDD_URL',)
_FLUIDD_CORE_FLUIDD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLUIDD_CORE_FLUIDD_ENDPOINT = _val
        break
_FLUIDD_CORE_FLUIDD_AVAILABLE = bool(_FLUIDD_CORE_FLUIDD_ENDPOINT)
_FLUIDD_CORE_FLUIDD_IMPORT_ERROR = None if _FLUIDD_CORE_FLUIDD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fluidd-core/fluidd adapter"
)


_logger = logging.getLogger("oktimas.fluidd_core_fluidd")


def is_fluidd_core_fluidd_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLUIDD_CORE_FLUIDD_AVAILABLE


def fluidd_core_fluidd_memory_add(text: str, namespace: str = "fluidd_core_fluidd") -> str:
    """Store a note in the OKTIMAS memory layer under the fluidd-core/fluidd namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fluidd_core_fluidd_memory_search(query: str, namespace: str = "fluidd_core_fluidd", k: int = 3) -> list:
    """Search OKTIMAS memory for fluidd-core/fluidd notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fluidd_core_fluidd_get_info() -> dict:
    """Return fluidd-core/fluidd integration info for discovery/registry."""
    return {
        "name": "fluidd-core/fluidd",
        "repo": "https://github.com/fluidd-core/fluidd",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLUIDD_CORE_FLUIDD_AVAILABLE,
        "load_error": _FLUIDD_CORE_FLUIDD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fluidd_core_fluidd_available",
            "fluidd_core_fluidd_memory_add",
            "fluidd_core_fluidd_memory_search",
        ],
    }


__all__ = [
    "is_fluidd_core_fluidd_available",
    "fluidd_core_fluidd_memory_add",
    "fluidd_core_fluidd_memory_search",
    "fluidd_core_fluidd_get_info",
]

if _FLUIDD_CORE_FLUIDD_AVAILABLE:
    _logger.info("fluidd-core/fluidd adapter configured")
else:
    _logger.debug("fluidd-core/fluidd adapter not configured")
