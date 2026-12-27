"""replica-skill integration for OKTIMAS.

replica-skill (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jakeschincariol/replica-skill

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REPLICA_SKILL_URL',)
_REPLICA_SKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REPLICA_SKILL_ENDPOINT = _val
        break
_REPLICA_SKILL_AVAILABLE = bool(_REPLICA_SKILL_ENDPOINT)
_REPLICA_SKILL_IMPORT_ERROR = None if _REPLICA_SKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the replica-skill adapter"
)


_logger = logging.getLogger("oktimas.replica_skill")


def is_replica_skill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REPLICA_SKILL_AVAILABLE


def replica_skill_memory_add(text: str, namespace: str = "replica_skill") -> str:
    """Store a note in the OKTIMAS memory layer under the replica-skill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def replica_skill_memory_search(query: str, namespace: str = "replica_skill", k: int = 3) -> list:
    """Search OKTIMAS memory for replica-skill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def replica_skill_get_info() -> dict:
    """Return replica-skill integration info for discovery/registry."""
    return {
        "name": "replica-skill",
        "repo": "https://github.com/jakeschincariol/replica-skill",
        "license": "unverified",
        "kind": "adapter",
        "available": _REPLICA_SKILL_AVAILABLE,
        "load_error": _REPLICA_SKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_replica_skill_available",
            "replica_skill_memory_add",
            "replica_skill_memory_search",
        ],
    }


__all__ = [
    "is_replica_skill_available",
    "replica_skill_memory_add",
    "replica_skill_memory_search",
    "replica_skill_get_info",
]

if _REPLICA_SKILL_AVAILABLE:
    _logger.info("replica-skill adapter configured")
else:
    _logger.debug("replica-skill adapter not configured")
