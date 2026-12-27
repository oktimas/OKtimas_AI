"""marp integration for OKTIMAS.

marp (unverified) [1335] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/marp-team/marp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MARP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MARP_ENDPOINT = _val
        break
_MARP_AVAILABLE = bool(_MARP_ENDPOINT)
_MARP_IMPORT_ERROR = None if _MARP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the marp adapter"
)


_logger = logging.getLogger("oktimas.marp")


def is_marp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MARP_AVAILABLE


def marp_memory_add(text: str, namespace: str = "marp") -> str:
    """Store a note in the OKTIMAS memory layer under the marp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def marp_memory_search(query: str, namespace: str = "marp", k: int = 3) -> list:
    """Search OKTIMAS memory for marp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def marp_get_info() -> dict:
    """Return marp integration info for discovery/registry."""
    return {
        "name": "marp",
        "repo": "https://github.com/marp-team/marp",
        "license": "unverified",
        "kind": "adapter",
        "available": _MARP_AVAILABLE,
        "load_error": _MARP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_marp_available",
            "marp_memory_add",
            "marp_memory_search",
        ],
    }


__all__ = [
    "is_marp_available",
    "marp_memory_add",
    "marp_memory_search",
    "marp_get_info",
]

if _MARP_AVAILABLE:
    _logger.info("marp adapter configured")
else:
    _logger.debug("marp adapter not configured")
