"""FreeSWITCH integration for OKTIMAS.

FreeSWITCH (unverified) [700] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/signalwire/freeswitch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FREESWITCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREESWITCH_ENDPOINT = _val
        break
_FREESWITCH_AVAILABLE = bool(_FREESWITCH_ENDPOINT)
_FREESWITCH_IMPORT_ERROR = None if _FREESWITCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FreeSWITCH adapter"
)


_logger = logging.getLogger("oktimas.freeswitch")


def is_freeswitch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREESWITCH_AVAILABLE


def freeswitch_memory_add(text: str, namespace: str = "freeswitch") -> str:
    """Store a note in the OKTIMAS memory layer under the FreeSWITCH namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def freeswitch_memory_search(query: str, namespace: str = "freeswitch", k: int = 3) -> list:
    """Search OKTIMAS memory for FreeSWITCH notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def freeswitch_get_info() -> dict:
    """Return FreeSWITCH integration info for discovery/registry."""
    return {
        "name": "FreeSWITCH",
        "repo": "https://github.com/signalwire/freeswitch",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREESWITCH_AVAILABLE,
        "load_error": _FREESWITCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_freeswitch_available",
            "freeswitch_memory_add",
            "freeswitch_memory_search",
        ],
    }


__all__ = [
    "is_freeswitch_available",
    "freeswitch_memory_add",
    "freeswitch_memory_search",
    "freeswitch_get_info",
]

if _FREESWITCH_AVAILABLE:
    _logger.info("FreeSWITCH adapter configured")
else:
    _logger.debug("FreeSWITCH adapter not configured")
