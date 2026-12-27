"""cangjie-skill integration for OKTIMAS.

cangjie-skill (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kangarooking/cangjie-skill

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CANGJIE_SKILL_URL',)
_CANGJIE_SKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CANGJIE_SKILL_ENDPOINT = _val
        break
_CANGJIE_SKILL_AVAILABLE = bool(_CANGJIE_SKILL_ENDPOINT)
_CANGJIE_SKILL_IMPORT_ERROR = None if _CANGJIE_SKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cangjie-skill adapter"
)


_logger = logging.getLogger("oktimas.cangjie_skill")


def is_cangjie_skill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CANGJIE_SKILL_AVAILABLE


def cangjie_skill_memory_add(text: str, namespace: str = "cangjie_skill") -> str:
    """Store a note in the OKTIMAS memory layer under the cangjie-skill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cangjie_skill_memory_search(query: str, namespace: str = "cangjie_skill", k: int = 3) -> list:
    """Search OKTIMAS memory for cangjie-skill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cangjie_skill_get_info() -> dict:
    """Return cangjie-skill integration info for discovery/registry."""
    return {
        "name": "cangjie-skill",
        "repo": "https://github.com/kangarooking/cangjie-skill",
        "license": "unverified",
        "kind": "adapter",
        "available": _CANGJIE_SKILL_AVAILABLE,
        "load_error": _CANGJIE_SKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cangjie_skill_available",
            "cangjie_skill_memory_add",
            "cangjie_skill_memory_search",
        ],
    }


__all__ = [
    "is_cangjie_skill_available",
    "cangjie_skill_memory_add",
    "cangjie_skill_memory_search",
    "cangjie_skill_get_info",
]

if _CANGJIE_SKILL_AVAILABLE:
    _logger.info("cangjie-skill adapter configured")
else:
    _logger.debug("cangjie-skill adapter not configured")
