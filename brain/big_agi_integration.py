"""big-AGI integration for OKTIMAS.

big-AGI (unverified) [320] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/enricoros/big-AGI

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BIG_AGI_URL',)
_BIG_AGI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIG_AGI_ENDPOINT = _val
        break
_BIG_AGI_AVAILABLE = bool(_BIG_AGI_ENDPOINT)
_BIG_AGI_IMPORT_ERROR = None if _BIG_AGI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the big-AGI adapter"
)


_logger = logging.getLogger("oktimas.big_agi")


def is_big_agi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIG_AGI_AVAILABLE


def big_agi_memory_add(text: str, namespace: str = "big_agi") -> str:
    """Store a note in the OKTIMAS memory layer under the big-AGI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def big_agi_memory_search(query: str, namespace: str = "big_agi", k: int = 3) -> list:
    """Search OKTIMAS memory for big-AGI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def big_agi_get_info() -> dict:
    """Return big-AGI integration info for discovery/registry."""
    return {
        "name": "big-AGI",
        "repo": "https://github.com/enricoros/big-AGI",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIG_AGI_AVAILABLE,
        "load_error": _BIG_AGI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_big_agi_available",
            "big_agi_memory_add",
            "big_agi_memory_search",
        ],
    }


__all__ = [
    "is_big_agi_available",
    "big_agi_memory_add",
    "big_agi_memory_search",
    "big_agi_get_info",
]

if _BIG_AGI_AVAILABLE:
    _logger.info("big-AGI adapter configured")
else:
    _logger.debug("big-AGI adapter not configured")
