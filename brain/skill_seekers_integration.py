"""Skill_Seekers integration for OKTIMAS.

Skill_Seekers (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yusufkaraaslan/skill_seekers

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SKILL_SEEKERS_URL',)
_SKILL_SEEKERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SKILL_SEEKERS_ENDPOINT = _val
        break
_SKILL_SEEKERS_AVAILABLE = bool(_SKILL_SEEKERS_ENDPOINT)
_SKILL_SEEKERS_IMPORT_ERROR = None if _SKILL_SEEKERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Skill_Seekers adapter"
)


_logger = logging.getLogger("oktimas.skill_seekers")


def is_skill_seekers_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SKILL_SEEKERS_AVAILABLE


def skill_seekers_memory_add(text: str, namespace: str = "skill_seekers") -> str:
    """Store a note in the OKTIMAS memory layer under the Skill_Seekers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skill_seekers_memory_search(query: str, namespace: str = "skill_seekers", k: int = 3) -> list:
    """Search OKTIMAS memory for Skill_Seekers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skill_seekers_get_info() -> dict:
    """Return Skill_Seekers integration info for discovery/registry."""
    return {
        "name": "Skill_Seekers",
        "repo": "https://github.com/yusufkaraaslan/skill_seekers",
        "license": "unverified",
        "kind": "adapter",
        "available": _SKILL_SEEKERS_AVAILABLE,
        "load_error": _SKILL_SEEKERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_skill_seekers_available",
            "skill_seekers_memory_add",
            "skill_seekers_memory_search",
        ],
    }


__all__ = [
    "is_skill_seekers_available",
    "skill_seekers_memory_add",
    "skill_seekers_memory_search",
    "skill_seekers_get_info",
]

if _SKILL_SEEKERS_AVAILABLE:
    _logger.info("Skill_Seekers adapter configured")
else:
    _logger.debug("Skill_Seekers adapter not configured")
