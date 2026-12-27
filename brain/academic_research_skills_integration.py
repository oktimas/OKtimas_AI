"""academic-research-skills integration for OKTIMAS.

academic-research-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Imbad0202/academic-research-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ACADEMIC_RESEARCH_SKILLS_URL',)
_ACADEMIC_RESEARCH_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACADEMIC_RESEARCH_SKILLS_ENDPOINT = _val
        break
_ACADEMIC_RESEARCH_SKILLS_AVAILABLE = bool(_ACADEMIC_RESEARCH_SKILLS_ENDPOINT)
_ACADEMIC_RESEARCH_SKILLS_IMPORT_ERROR = None if _ACADEMIC_RESEARCH_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the academic-research-skills adapter"
)


_logger = logging.getLogger("oktimas.academic_research_skills")


def is_academic_research_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACADEMIC_RESEARCH_SKILLS_AVAILABLE


def academic_research_skills_memory_add(text: str, namespace: str = "academic_research_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the academic-research-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def academic_research_skills_memory_search(query: str, namespace: str = "academic_research_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for academic-research-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def academic_research_skills_get_info() -> dict:
    """Return academic-research-skills integration info for discovery/registry."""
    return {
        "name": "academic-research-skills",
        "repo": "https://github.com/Imbad0202/academic-research-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _ACADEMIC_RESEARCH_SKILLS_AVAILABLE,
        "load_error": _ACADEMIC_RESEARCH_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_academic_research_skills_available",
            "academic_research_skills_memory_add",
            "academic_research_skills_memory_search",
        ],
    }


__all__ = [
    "is_academic_research_skills_available",
    "academic_research_skills_memory_add",
    "academic_research_skills_memory_search",
    "academic_research_skills_get_info",
]

if _ACADEMIC_RESEARCH_SKILLS_AVAILABLE:
    _logger.info("academic-research-skills adapter configured")
else:
    _logger.debug("academic-research-skills adapter not configured")
