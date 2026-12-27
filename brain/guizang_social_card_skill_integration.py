"""guizang-social-card-skill integration for OKTIMAS.

guizang-social-card-skill (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/op7418/guizang-social-card-skill

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GUIZANG_SOCIAL_CARD_SKILL_URL',)
_GUIZANG_SOCIAL_CARD_SKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GUIZANG_SOCIAL_CARD_SKILL_ENDPOINT = _val
        break
_GUIZANG_SOCIAL_CARD_SKILL_AVAILABLE = bool(_GUIZANG_SOCIAL_CARD_SKILL_ENDPOINT)
_GUIZANG_SOCIAL_CARD_SKILL_IMPORT_ERROR = None if _GUIZANG_SOCIAL_CARD_SKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the guizang-social-card-skill adapter"
)


_logger = logging.getLogger("oktimas.guizang_social_card_skill")


def is_guizang_social_card_skill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GUIZANG_SOCIAL_CARD_SKILL_AVAILABLE


def guizang_social_card_skill_memory_add(text: str, namespace: str = "guizang_social_card_skill") -> str:
    """Store a note in the OKTIMAS memory layer under the guizang-social-card-skill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def guizang_social_card_skill_memory_search(query: str, namespace: str = "guizang_social_card_skill", k: int = 3) -> list:
    """Search OKTIMAS memory for guizang-social-card-skill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def guizang_social_card_skill_get_info() -> dict:
    """Return guizang-social-card-skill integration info for discovery/registry."""
    return {
        "name": "guizang-social-card-skill",
        "repo": "https://github.com/op7418/guizang-social-card-skill",
        "license": "unverified",
        "kind": "adapter",
        "available": _GUIZANG_SOCIAL_CARD_SKILL_AVAILABLE,
        "load_error": _GUIZANG_SOCIAL_CARD_SKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_guizang_social_card_skill_available",
            "guizang_social_card_skill_memory_add",
            "guizang_social_card_skill_memory_search",
        ],
    }


__all__ = [
    "is_guizang_social_card_skill_available",
    "guizang_social_card_skill_memory_add",
    "guizang_social_card_skill_memory_search",
    "guizang_social_card_skill_get_info",
]

if _GUIZANG_SOCIAL_CARD_SKILL_AVAILABLE:
    _logger.info("guizang-social-card-skill adapter configured")
else:
    _logger.debug("guizang-social-card-skill adapter not configured")
