"""pulsejet/memories integration for OKTIMAS.

pulsejet/memories (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pulsejet/memories

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PULSEJET_MEMORIES_URL',)
_PULSEJET_MEMORIES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PULSEJET_MEMORIES_ENDPOINT = _val
        break
_PULSEJET_MEMORIES_AVAILABLE = bool(_PULSEJET_MEMORIES_ENDPOINT)
_PULSEJET_MEMORIES_IMPORT_ERROR = None if _PULSEJET_MEMORIES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pulsejet/memories adapter"
)


_logger = logging.getLogger("oktimas.pulsejet_memories")


def is_pulsejet_memories_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PULSEJET_MEMORIES_AVAILABLE


def pulsejet_memories_memory_add(text: str, namespace: str = "pulsejet_memories") -> str:
    """Store a note in the OKTIMAS memory layer under the pulsejet/memories namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pulsejet_memories_memory_search(query: str, namespace: str = "pulsejet_memories", k: int = 3) -> list:
    """Search OKTIMAS memory for pulsejet/memories notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pulsejet_memories_get_info() -> dict:
    """Return pulsejet/memories integration info for discovery/registry."""
    return {
        "name": "pulsejet/memories",
        "repo": "https://github.com/pulsejet/memories",
        "license": "unverified",
        "kind": "adapter",
        "available": _PULSEJET_MEMORIES_AVAILABLE,
        "load_error": _PULSEJET_MEMORIES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pulsejet_memories_available",
            "pulsejet_memories_memory_add",
            "pulsejet_memories_memory_search",
        ],
    }


__all__ = [
    "is_pulsejet_memories_available",
    "pulsejet_memories_memory_add",
    "pulsejet_memories_memory_search",
    "pulsejet_memories_get_info",
]

if _PULSEJET_MEMORIES_AVAILABLE:
    _logger.info("pulsejet/memories adapter configured")
else:
    _logger.debug("pulsejet/memories adapter not configured")
