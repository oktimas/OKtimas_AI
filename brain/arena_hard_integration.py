"""Arena-Hard integration for OKTIMAS.

Arena-Hard (Apache-2.0) [B191] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lmarena/arena-hard-auto

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARENA_HARD_DIR',)
_ARENA_HARD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARENA_HARD_ENDPOINT = _val
        break
_ARENA_HARD_AVAILABLE = bool(_ARENA_HARD_ENDPOINT)
_ARENA_HARD_IMPORT_ERROR = None if _ARENA_HARD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Arena-Hard adapter"
)


_logger = logging.getLogger("oktimas.arena_hard")


def is_arena_hard_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARENA_HARD_AVAILABLE


def arena_hard_memory_add(text: str, namespace: str = "arena_hard") -> str:
    """Store a note in the OKTIMAS memory layer under the Arena-Hard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def arena_hard_memory_search(query: str, namespace: str = "arena_hard", k: int = 3) -> list:
    """Search OKTIMAS memory for Arena-Hard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def arena_hard_get_info() -> dict:
    """Return Arena-Hard integration info for discovery/registry."""
    return {
        "name": "Arena-Hard",
        "repo": "https://github.com/lmarena/arena-hard-auto",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ARENA_HARD_AVAILABLE,
        "load_error": _ARENA_HARD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_arena_hard_available",
            "arena_hard_memory_add",
            "arena_hard_memory_search",
        ],
    }


__all__ = [
    "is_arena_hard_available",
    "arena_hard_memory_add",
    "arena_hard_memory_search",
    "arena_hard_get_info",
]

if _ARENA_HARD_AVAILABLE:
    _logger.info("Arena-Hard adapter configured")
else:
    _logger.debug("Arena-Hard adapter not configured")
