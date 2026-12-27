"""Self-Consistency integration for OKTIMAS.

Self-Consistency (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dj-sorry/self_consistency

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SELF_CONSISTENCY_URL',)
_SELF_CONSISTENCY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SELF_CONSISTENCY_ENDPOINT = _val
        break
_SELF_CONSISTENCY_AVAILABLE = bool(_SELF_CONSISTENCY_ENDPOINT)
_SELF_CONSISTENCY_IMPORT_ERROR = None if _SELF_CONSISTENCY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Self-Consistency adapter"
)


_logger = logging.getLogger("oktimas.self_consistency")


def is_self_consistency_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SELF_CONSISTENCY_AVAILABLE


def self_consistency_memory_add(text: str, namespace: str = "self_consistency") -> str:
    """Store a note in the OKTIMAS memory layer under the Self-Consistency namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def self_consistency_memory_search(query: str, namespace: str = "self_consistency", k: int = 3) -> list:
    """Search OKTIMAS memory for Self-Consistency notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def self_consistency_get_info() -> dict:
    """Return Self-Consistency integration info for discovery/registry."""
    return {
        "name": "Self-Consistency",
        "repo": "https://github.com/dj-sorry/self_consistency",
        "license": "unverified",
        "kind": "adapter",
        "available": _SELF_CONSISTENCY_AVAILABLE,
        "load_error": _SELF_CONSISTENCY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_self_consistency_available",
            "self_consistency_memory_add",
            "self_consistency_memory_search",
        ],
    }


__all__ = [
    "is_self_consistency_available",
    "self_consistency_memory_add",
    "self_consistency_memory_search",
    "self_consistency_get_info",
]

if _SELF_CONSISTENCY_AVAILABLE:
    _logger.info("Self-Consistency adapter configured")
else:
    _logger.debug("Self-Consistency adapter not configured")
