"""skills integration for OKTIMAS.

skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google/skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOOGLE_SKILLS_URL',)
_GOOGLE_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOOGLE_SKILLS_ENDPOINT = _val
        break
_GOOGLE_SKILLS_AVAILABLE = bool(_GOOGLE_SKILLS_ENDPOINT)
_GOOGLE_SKILLS_IMPORT_ERROR = None if _GOOGLE_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the skills adapter"
)


_logger = logging.getLogger("oktimas.google_skills")


def is_google_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOOGLE_SKILLS_AVAILABLE


def google_skills_memory_add(text: str, namespace: str = "google_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def google_skills_memory_search(query: str, namespace: str = "google_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def google_skills_get_info() -> dict:
    """Return skills integration info for discovery/registry."""
    return {
        "name": "skills",
        "repo": "https://github.com/google/skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOOGLE_SKILLS_AVAILABLE,
        "load_error": _GOOGLE_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_google_skills_available",
            "google_skills_memory_add",
            "google_skills_memory_search",
        ],
    }


__all__ = [
    "is_google_skills_available",
    "google_skills_memory_add",
    "google_skills_memory_search",
    "google_skills_get_info",
]

if _GOOGLE_SKILLS_AVAILABLE:
    _logger.info("skills adapter configured")
else:
    _logger.debug("skills adapter not configured")
