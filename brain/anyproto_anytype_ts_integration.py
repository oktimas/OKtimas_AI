"""anyproto/anytype-ts integration for OKTIMAS.

anyproto/anytype-ts (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anyproto/anytype-ts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANYPROTO_ANYTYPE_TS_URL',)
_ANYPROTO_ANYTYPE_TS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANYPROTO_ANYTYPE_TS_ENDPOINT = _val
        break
_ANYPROTO_ANYTYPE_TS_AVAILABLE = bool(_ANYPROTO_ANYTYPE_TS_ENDPOINT)
_ANYPROTO_ANYTYPE_TS_IMPORT_ERROR = None if _ANYPROTO_ANYTYPE_TS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the anyproto/anytype-ts adapter"
)


_logger = logging.getLogger("oktimas.anyproto_anytype_ts")


def is_anyproto_anytype_ts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANYPROTO_ANYTYPE_TS_AVAILABLE


def anyproto_anytype_ts_memory_add(text: str, namespace: str = "anyproto_anytype_ts") -> str:
    """Store a note in the OKTIMAS memory layer under the anyproto/anytype-ts namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anyproto_anytype_ts_memory_search(query: str, namespace: str = "anyproto_anytype_ts", k: int = 3) -> list:
    """Search OKTIMAS memory for anyproto/anytype-ts notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anyproto_anytype_ts_get_info() -> dict:
    """Return anyproto/anytype-ts integration info for discovery/registry."""
    return {
        "name": "anyproto/anytype-ts",
        "repo": "https://github.com/anyproto/anytype-ts",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANYPROTO_ANYTYPE_TS_AVAILABLE,
        "load_error": _ANYPROTO_ANYTYPE_TS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anyproto_anytype_ts_available",
            "anyproto_anytype_ts_memory_add",
            "anyproto_anytype_ts_memory_search",
        ],
    }


__all__ = [
    "is_anyproto_anytype_ts_available",
    "anyproto_anytype_ts_memory_add",
    "anyproto_anytype_ts_memory_search",
    "anyproto_anytype_ts_get_info",
]

if _ANYPROTO_ANYTYPE_TS_AVAILABLE:
    _logger.info("anyproto/anytype-ts adapter configured")
else:
    _logger.debug("anyproto/anytype-ts adapter not configured")
