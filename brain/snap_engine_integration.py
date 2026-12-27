"""senbox-org/snap-engine integration for OKTIMAS.

senbox-org/snap-engine (unverified) [1292] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/senbox-org/snap-engine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SNAP_ENGINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SNAP_ENGINE_ENDPOINT = _val
        break
_SNAP_ENGINE_AVAILABLE = bool(_SNAP_ENGINE_ENDPOINT)
_SNAP_ENGINE_IMPORT_ERROR = None if _SNAP_ENGINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the senbox-org/snap-engine adapter"
)


_logger = logging.getLogger("oktimas.snap_engine")


def is_snap_engine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SNAP_ENGINE_AVAILABLE


def snap_engine_memory_add(text: str, namespace: str = "snap_engine") -> str:
    """Store a note in the OKTIMAS memory layer under the senbox-org/snap-engine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def snap_engine_memory_search(query: str, namespace: str = "snap_engine", k: int = 3) -> list:
    """Search OKTIMAS memory for senbox-org/snap-engine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def snap_engine_get_info() -> dict:
    """Return senbox-org/snap-engine integration info for discovery/registry."""
    return {
        "name": "senbox-org/snap-engine",
        "repo": "https://github.com/senbox-org/snap-engine",
        "license": "unverified",
        "kind": "adapter",
        "available": _SNAP_ENGINE_AVAILABLE,
        "load_error": _SNAP_ENGINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_snap_engine_available",
            "snap_engine_memory_add",
            "snap_engine_memory_search",
        ],
    }


__all__ = [
    "is_snap_engine_available",
    "snap_engine_memory_add",
    "snap_engine_memory_search",
    "snap_engine_get_info",
]

if _SNAP_ENGINE_AVAILABLE:
    _logger.info("senbox-org/snap-engine adapter configured")
else:
    _logger.debug("senbox-org/snap-engine adapter not configured")
