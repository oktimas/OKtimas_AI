"""diegosouzapw/OmniRoute integration for OKTIMAS.

diegosouzapw/OmniRoute (unverified) [1237] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cheaper-inference/OmniRoute

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OMNIROUTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OMNIROUTE_ENDPOINT = _val
        break
_OMNIROUTE_AVAILABLE = bool(_OMNIROUTE_ENDPOINT)
_OMNIROUTE_IMPORT_ERROR = None if _OMNIROUTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the diegosouzapw/OmniRoute adapter"
)


_logger = logging.getLogger("oktimas.omniroute")


def is_omniroute_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OMNIROUTE_AVAILABLE


def omniroute_memory_add(text: str, namespace: str = "omniroute") -> str:
    """Store a note in the OKTIMAS memory layer under the diegosouzapw/OmniRoute namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def omniroute_memory_search(query: str, namespace: str = "omniroute", k: int = 3) -> list:
    """Search OKTIMAS memory for diegosouzapw/OmniRoute notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def omniroute_get_info() -> dict:
    """Return diegosouzapw/OmniRoute integration info for discovery/registry."""
    return {
        "name": "diegosouzapw/OmniRoute",
        "repo": "https://github.com/cheaper-inference/OmniRoute",
        "license": "unverified",
        "kind": "adapter",
        "available": _OMNIROUTE_AVAILABLE,
        "load_error": _OMNIROUTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_omniroute_available",
            "omniroute_memory_add",
            "omniroute_memory_search",
        ],
    }


__all__ = [
    "is_omniroute_available",
    "omniroute_memory_add",
    "omniroute_memory_search",
    "omniroute_get_info",
]

if _OMNIROUTE_AVAILABLE:
    _logger.info("diegosouzapw/OmniRoute adapter configured")
else:
    _logger.debug("diegosouzapw/OmniRoute adapter not configured")
