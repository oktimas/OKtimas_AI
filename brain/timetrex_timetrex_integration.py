"""TimeTrex/TimeTrex integration for OKTIMAS.

TimeTrex/TimeTrex (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TimeTrex/TimeTrex

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TIMETREX_TIMETREX_URL',)
_TIMETREX_TIMETREX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TIMETREX_TIMETREX_ENDPOINT = _val
        break
_TIMETREX_TIMETREX_AVAILABLE = bool(_TIMETREX_TIMETREX_ENDPOINT)
_TIMETREX_TIMETREX_IMPORT_ERROR = None if _TIMETREX_TIMETREX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TimeTrex/TimeTrex adapter"
)


_logger = logging.getLogger("oktimas.timetrex_timetrex")


def is_timetrex_timetrex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TIMETREX_TIMETREX_AVAILABLE


def timetrex_timetrex_memory_add(text: str, namespace: str = "timetrex_timetrex") -> str:
    """Store a note in the OKTIMAS memory layer under the TimeTrex/TimeTrex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def timetrex_timetrex_memory_search(query: str, namespace: str = "timetrex_timetrex", k: int = 3) -> list:
    """Search OKTIMAS memory for TimeTrex/TimeTrex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def timetrex_timetrex_get_info() -> dict:
    """Return TimeTrex/TimeTrex integration info for discovery/registry."""
    return {
        "name": "TimeTrex/TimeTrex",
        "repo": "https://github.com/TimeTrex/TimeTrex",
        "license": "unverified",
        "kind": "adapter",
        "available": _TIMETREX_TIMETREX_AVAILABLE,
        "load_error": _TIMETREX_TIMETREX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_timetrex_timetrex_available",
            "timetrex_timetrex_memory_add",
            "timetrex_timetrex_memory_search",
        ],
    }


__all__ = [
    "is_timetrex_timetrex_available",
    "timetrex_timetrex_memory_add",
    "timetrex_timetrex_memory_search",
    "timetrex_timetrex_get_info",
]

if _TIMETREX_TIMETREX_AVAILABLE:
    _logger.info("TimeTrex/TimeTrex adapter configured")
else:
    _logger.debug("TimeTrex/TimeTrex adapter not configured")
