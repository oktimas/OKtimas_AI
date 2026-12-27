"""s1 integration for OKTIMAS.

s1 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/simplescaling/s1

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('S1_URL',)
_S1_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _S1_ENDPOINT = _val
        break
_S1_AVAILABLE = bool(_S1_ENDPOINT)
_S1_IMPORT_ERROR = None if _S1_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the s1 adapter"
)


_logger = logging.getLogger("oktimas.s1")


def is_s1_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _S1_AVAILABLE


def s1_memory_add(text: str, namespace: str = "s1") -> str:
    """Store a note in the OKTIMAS memory layer under the s1 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def s1_memory_search(query: str, namespace: str = "s1", k: int = 3) -> list:
    """Search OKTIMAS memory for s1 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def s1_get_info() -> dict:
    """Return s1 integration info for discovery/registry."""
    return {
        "name": "s1",
        "repo": "https://github.com/simplescaling/s1",
        "license": "unverified",
        "kind": "adapter",
        "available": _S1_AVAILABLE,
        "load_error": _S1_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_s1_available",
            "s1_memory_add",
            "s1_memory_search",
        ],
    }


__all__ = [
    "is_s1_available",
    "s1_memory_add",
    "s1_memory_search",
    "s1_get_info",
]

if _S1_AVAILABLE:
    _logger.info("s1 adapter configured")
else:
    _logger.debug("s1 adapter not configured")
