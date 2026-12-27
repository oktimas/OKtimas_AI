"""khazix-skills integration for OKTIMAS.

khazix-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kkkkhazix/khazix-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KHAZIX_SKILLS_URL',)
_KHAZIX_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KHAZIX_SKILLS_ENDPOINT = _val
        break
_KHAZIX_SKILLS_AVAILABLE = bool(_KHAZIX_SKILLS_ENDPOINT)
_KHAZIX_SKILLS_IMPORT_ERROR = None if _KHAZIX_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the khazix-skills adapter"
)


_logger = logging.getLogger("oktimas.khazix_skills")


def is_khazix_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KHAZIX_SKILLS_AVAILABLE


def khazix_skills_memory_add(text: str, namespace: str = "khazix_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the khazix-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def khazix_skills_memory_search(query: str, namespace: str = "khazix_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for khazix-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def khazix_skills_get_info() -> dict:
    """Return khazix-skills integration info for discovery/registry."""
    return {
        "name": "khazix-skills",
        "repo": "https://github.com/kkkkhazix/khazix-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _KHAZIX_SKILLS_AVAILABLE,
        "load_error": _KHAZIX_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_khazix_skills_available",
            "khazix_skills_memory_add",
            "khazix_skills_memory_search",
        ],
    }


__all__ = [
    "is_khazix_skills_available",
    "khazix_skills_memory_add",
    "khazix_skills_memory_search",
    "khazix_skills_get_info",
]

if _KHAZIX_SKILLS_AVAILABLE:
    _logger.info("khazix-skills adapter configured")
else:
    _logger.debug("khazix-skills adapter not configured")
