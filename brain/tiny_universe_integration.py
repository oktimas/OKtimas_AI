"""tiny-universe integration for OKTIMAS.

tiny-universe (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datawhalechina/tiny-universe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TINY_UNIVERSE_URL',)
_TINY_UNIVERSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TINY_UNIVERSE_ENDPOINT = _val
        break
_TINY_UNIVERSE_AVAILABLE = bool(_TINY_UNIVERSE_ENDPOINT)
_TINY_UNIVERSE_IMPORT_ERROR = None if _TINY_UNIVERSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tiny-universe adapter"
)


_logger = logging.getLogger("oktimas.tiny_universe")


def is_tiny_universe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TINY_UNIVERSE_AVAILABLE


def tiny_universe_memory_add(text: str, namespace: str = "tiny_universe") -> str:
    """Store a note in the OKTIMAS memory layer under the tiny-universe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tiny_universe_memory_search(query: str, namespace: str = "tiny_universe", k: int = 3) -> list:
    """Search OKTIMAS memory for tiny-universe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tiny_universe_get_info() -> dict:
    """Return tiny-universe integration info for discovery/registry."""
    return {
        "name": "tiny-universe",
        "repo": "https://github.com/datawhalechina/tiny-universe",
        "license": "unverified",
        "kind": "adapter",
        "available": _TINY_UNIVERSE_AVAILABLE,
        "load_error": _TINY_UNIVERSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tiny_universe_available",
            "tiny_universe_memory_add",
            "tiny_universe_memory_search",
        ],
    }


__all__ = [
    "is_tiny_universe_available",
    "tiny_universe_memory_add",
    "tiny_universe_memory_search",
    "tiny_universe_get_info",
]

if _TINY_UNIVERSE_AVAILABLE:
    _logger.info("tiny-universe adapter configured")
else:
    _logger.debug("tiny-universe adapter not configured")
