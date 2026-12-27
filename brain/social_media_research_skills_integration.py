"""social-media-research-skills integration for OKTIMAS.

social-media-research-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/scrapecreators/social-media-research-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SOCIAL_MEDIA_RESEARCH_SKILLS_URL',)
_SOCIAL_MEDIA_RESEARCH_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOCIAL_MEDIA_RESEARCH_SKILLS_ENDPOINT = _val
        break
_SOCIAL_MEDIA_RESEARCH_SKILLS_AVAILABLE = bool(_SOCIAL_MEDIA_RESEARCH_SKILLS_ENDPOINT)
_SOCIAL_MEDIA_RESEARCH_SKILLS_IMPORT_ERROR = None if _SOCIAL_MEDIA_RESEARCH_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the social-media-research-skills adapter"
)


_logger = logging.getLogger("oktimas.social_media_research_skills")


def is_social_media_research_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOCIAL_MEDIA_RESEARCH_SKILLS_AVAILABLE


def social_media_research_skills_memory_add(text: str, namespace: str = "social_media_research_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the social-media-research-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def social_media_research_skills_memory_search(query: str, namespace: str = "social_media_research_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for social-media-research-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def social_media_research_skills_get_info() -> dict:
    """Return social-media-research-skills integration info for discovery/registry."""
    return {
        "name": "social-media-research-skills",
        "repo": "https://github.com/scrapecreators/social-media-research-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOCIAL_MEDIA_RESEARCH_SKILLS_AVAILABLE,
        "load_error": _SOCIAL_MEDIA_RESEARCH_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_social_media_research_skills_available",
            "social_media_research_skills_memory_add",
            "social_media_research_skills_memory_search",
        ],
    }


__all__ = [
    "is_social_media_research_skills_available",
    "social_media_research_skills_memory_add",
    "social_media_research_skills_memory_search",
    "social_media_research_skills_get_info",
]

if _SOCIAL_MEDIA_RESEARCH_SKILLS_AVAILABLE:
    _logger.info("social-media-research-skills adapter configured")
else:
    _logger.debug("social-media-research-skills adapter not configured")
