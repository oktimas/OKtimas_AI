"""StarCoder2 integration for OKTIMAS.

StarCoder2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bigcode-project/starcoder2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STARCODER2_URL',)
_STARCODER2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STARCODER2_ENDPOINT = _val
        break
_STARCODER2_AVAILABLE = bool(_STARCODER2_ENDPOINT)
_STARCODER2_IMPORT_ERROR = None if _STARCODER2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the StarCoder2 adapter"
)


_logger = logging.getLogger("oktimas.starcoder2")


def is_starcoder2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STARCODER2_AVAILABLE


def starcoder2_memory_add(text: str, namespace: str = "starcoder2") -> str:
    """Store a note in the OKTIMAS memory layer under the StarCoder2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def starcoder2_memory_search(query: str, namespace: str = "starcoder2", k: int = 3) -> list:
    """Search OKTIMAS memory for StarCoder2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def starcoder2_get_info() -> dict:
    """Return StarCoder2 integration info for discovery/registry."""
    return {
        "name": "StarCoder2",
        "repo": "https://github.com/bigcode-project/starcoder2",
        "license": "unverified",
        "kind": "adapter",
        "available": _STARCODER2_AVAILABLE,
        "load_error": _STARCODER2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_starcoder2_available",
            "starcoder2_memory_add",
            "starcoder2_memory_search",
        ],
    }


__all__ = [
    "is_starcoder2_available",
    "starcoder2_memory_add",
    "starcoder2_memory_search",
    "starcoder2_get_info",
]

if _STARCODER2_AVAILABLE:
    _logger.info("StarCoder2 adapter configured")
else:
    _logger.debug("StarCoder2 adapter not configured")
