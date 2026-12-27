"""taste-skill integration for OKTIMAS.

taste-skill (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/leonxlnx/taste-skill

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TASTE_SKILL_URL',)
_TASTE_SKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TASTE_SKILL_ENDPOINT = _val
        break
_TASTE_SKILL_AVAILABLE = bool(_TASTE_SKILL_ENDPOINT)
_TASTE_SKILL_IMPORT_ERROR = None if _TASTE_SKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the taste-skill adapter"
)


_logger = logging.getLogger("oktimas.taste_skill")


def is_taste_skill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TASTE_SKILL_AVAILABLE


def taste_skill_memory_add(text: str, namespace: str = "taste_skill") -> str:
    """Store a note in the OKTIMAS memory layer under the taste-skill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def taste_skill_memory_search(query: str, namespace: str = "taste_skill", k: int = 3) -> list:
    """Search OKTIMAS memory for taste-skill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def taste_skill_get_info() -> dict:
    """Return taste-skill integration info for discovery/registry."""
    return {
        "name": "taste-skill",
        "repo": "https://github.com/leonxlnx/taste-skill",
        "license": "unverified",
        "kind": "adapter",
        "available": _TASTE_SKILL_AVAILABLE,
        "load_error": _TASTE_SKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_taste_skill_available",
            "taste_skill_memory_add",
            "taste_skill_memory_search",
        ],
    }


__all__ = [
    "is_taste_skill_available",
    "taste_skill_memory_add",
    "taste_skill_memory_search",
    "taste_skill_get_info",
]

if _TASTE_SKILL_AVAILABLE:
    _logger.info("taste-skill adapter configured")
else:
    _logger.debug("taste-skill adapter not configured")
