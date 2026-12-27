"""obsidian-skills integration for OKTIMAS.

obsidian-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/obsidianmd/obsidian-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OBSIDIAN_SKILLS_URL',)
_OBSIDIAN_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OBSIDIAN_SKILLS_ENDPOINT = _val
        break
_OBSIDIAN_SKILLS_AVAILABLE = bool(_OBSIDIAN_SKILLS_ENDPOINT)
_OBSIDIAN_SKILLS_IMPORT_ERROR = None if _OBSIDIAN_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the obsidian-skills adapter"
)


_logger = logging.getLogger("oktimas.obsidian_skills")


def is_obsidian_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OBSIDIAN_SKILLS_AVAILABLE


def obsidian_skills_memory_add(text: str, namespace: str = "obsidian_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the obsidian-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def obsidian_skills_memory_search(query: str, namespace: str = "obsidian_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for obsidian-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def obsidian_skills_get_info() -> dict:
    """Return obsidian-skills integration info for discovery/registry."""
    return {
        "name": "obsidian-skills",
        "repo": "https://github.com/obsidianmd/obsidian-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _OBSIDIAN_SKILLS_AVAILABLE,
        "load_error": _OBSIDIAN_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_obsidian_skills_available",
            "obsidian_skills_memory_add",
            "obsidian_skills_memory_search",
        ],
    }


__all__ = [
    "is_obsidian_skills_available",
    "obsidian_skills_memory_add",
    "obsidian_skills_memory_search",
    "obsidian_skills_get_info",
]

if _OBSIDIAN_SKILLS_AVAILABLE:
    _logger.info("obsidian-skills adapter configured")
else:
    _logger.debug("obsidian-skills adapter not configured")
