"""Supabase Realtime integration for OKTIMAS.

Supabase Realtime (unverified) [439] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/supabase/realtime

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUPABASE_REALTIME_URL',)
_SUPABASE_REALTIME_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPABASE_REALTIME_ENDPOINT = _val
        break
_SUPABASE_REALTIME_AVAILABLE = bool(_SUPABASE_REALTIME_ENDPOINT)
_SUPABASE_REALTIME_IMPORT_ERROR = None if _SUPABASE_REALTIME_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Supabase Realtime adapter"
)


_logger = logging.getLogger("oktimas.supabase_realtime")


def is_supabase_realtime_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPABASE_REALTIME_AVAILABLE


def supabase_realtime_memory_add(text: str, namespace: str = "supabase_realtime") -> str:
    """Store a note in the OKTIMAS memory layer under the Supabase Realtime namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def supabase_realtime_memory_search(query: str, namespace: str = "supabase_realtime", k: int = 3) -> list:
    """Search OKTIMAS memory for Supabase Realtime notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def supabase_realtime_get_info() -> dict:
    """Return Supabase Realtime integration info for discovery/registry."""
    return {
        "name": "Supabase Realtime",
        "repo": "https://github.com/supabase/realtime",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUPABASE_REALTIME_AVAILABLE,
        "load_error": _SUPABASE_REALTIME_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_supabase_realtime_available",
            "supabase_realtime_memory_add",
            "supabase_realtime_memory_search",
        ],
    }


__all__ = [
    "is_supabase_realtime_available",
    "supabase_realtime_memory_add",
    "supabase_realtime_memory_search",
    "supabase_realtime_get_info",
]

if _SUPABASE_REALTIME_AVAILABLE:
    _logger.info("Supabase Realtime adapter configured")
else:
    _logger.debug("Supabase Realtime adapter not configured")
