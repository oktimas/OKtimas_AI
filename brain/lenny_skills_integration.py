"""lenny-skills integration for OKTIMAS.

lenny-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RefoundAI/lenny-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LENNY_SKILLS_URL',)
_LENNY_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LENNY_SKILLS_ENDPOINT = _val
        break
_LENNY_SKILLS_AVAILABLE = bool(_LENNY_SKILLS_ENDPOINT)
_LENNY_SKILLS_IMPORT_ERROR = None if _LENNY_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lenny-skills adapter"
)


_logger = logging.getLogger("oktimas.lenny_skills")


def is_lenny_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LENNY_SKILLS_AVAILABLE


def lenny_skills_memory_add(text: str, namespace: str = "lenny_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the lenny-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lenny_skills_memory_search(query: str, namespace: str = "lenny_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for lenny-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lenny_skills_get_info() -> dict:
    """Return lenny-skills integration info for discovery/registry."""
    return {
        "name": "lenny-skills",
        "repo": "https://github.com/RefoundAI/lenny-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _LENNY_SKILLS_AVAILABLE,
        "load_error": _LENNY_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lenny_skills_available",
            "lenny_skills_memory_add",
            "lenny_skills_memory_search",
        ],
    }


__all__ = [
    "is_lenny_skills_available",
    "lenny_skills_memory_add",
    "lenny_skills_memory_search",
    "lenny_skills_get_info",
]

if _LENNY_SKILLS_AVAILABLE:
    _logger.info("lenny-skills adapter configured")
else:
    _logger.debug("lenny-skills adapter not configured")
