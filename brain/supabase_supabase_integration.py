"""supabase integration for OKTIMAS.

supabase (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/supabase/supabase

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUPABASE_SUPABASE_URL',)
_SUPABASE_SUPABASE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPABASE_SUPABASE_ENDPOINT = _val
        break
_SUPABASE_SUPABASE_AVAILABLE = bool(_SUPABASE_SUPABASE_ENDPOINT)
_SUPABASE_SUPABASE_IMPORT_ERROR = None if _SUPABASE_SUPABASE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the supabase adapter"
)


_logger = logging.getLogger("oktimas.supabase_supabase")


def is_supabase_supabase_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPABASE_SUPABASE_AVAILABLE


def supabase_supabase_memory_add(text: str, namespace: str = "supabase_supabase") -> str:
    """Store a note in the OKTIMAS memory layer under the supabase namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def supabase_supabase_memory_search(query: str, namespace: str = "supabase_supabase", k: int = 3) -> list:
    """Search OKTIMAS memory for supabase notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def supabase_supabase_get_info() -> dict:
    """Return supabase integration info for discovery/registry."""
    return {
        "name": "supabase",
        "repo": "https://github.com/supabase/supabase",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SUPABASE_SUPABASE_AVAILABLE,
        "load_error": _SUPABASE_SUPABASE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_supabase_supabase_available",
            "supabase_supabase_memory_add",
            "supabase_supabase_memory_search",
        ],
    }


__all__ = [
    "is_supabase_supabase_available",
    "supabase_supabase_memory_add",
    "supabase_supabase_memory_search",
    "supabase_supabase_get_info",
]

if _SUPABASE_SUPABASE_AVAILABLE:
    _logger.info("supabase adapter configured")
else:
    _logger.debug("supabase adapter not configured")
