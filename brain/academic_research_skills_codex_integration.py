"""academic-research-skills-codex integration for OKTIMAS.

academic-research-skills-codex (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Imbad0202/academic-research-skills-codex

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ACADEMIC_RESEARCH_SKILLS_CODEX_URL',)
_ACADEMIC_RESEARCH_SKILLS_CODEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACADEMIC_RESEARCH_SKILLS_CODEX_ENDPOINT = _val
        break
_ACADEMIC_RESEARCH_SKILLS_CODEX_AVAILABLE = bool(_ACADEMIC_RESEARCH_SKILLS_CODEX_ENDPOINT)
_ACADEMIC_RESEARCH_SKILLS_CODEX_IMPORT_ERROR = None if _ACADEMIC_RESEARCH_SKILLS_CODEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the academic-research-skills-codex adapter"
)


_logger = logging.getLogger("oktimas.academic_research_skills_codex")


def is_academic_research_skills_codex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACADEMIC_RESEARCH_SKILLS_CODEX_AVAILABLE


def academic_research_skills_codex_memory_add(text: str, namespace: str = "academic_research_skills_codex") -> str:
    """Store a note in the OKTIMAS memory layer under the academic-research-skills-codex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def academic_research_skills_codex_memory_search(query: str, namespace: str = "academic_research_skills_codex", k: int = 3) -> list:
    """Search OKTIMAS memory for academic-research-skills-codex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def academic_research_skills_codex_get_info() -> dict:
    """Return academic-research-skills-codex integration info for discovery/registry."""
    return {
        "name": "academic-research-skills-codex",
        "repo": "https://github.com/Imbad0202/academic-research-skills-codex",
        "license": "unverified",
        "kind": "adapter",
        "available": _ACADEMIC_RESEARCH_SKILLS_CODEX_AVAILABLE,
        "load_error": _ACADEMIC_RESEARCH_SKILLS_CODEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_academic_research_skills_codex_available",
            "academic_research_skills_codex_memory_add",
            "academic_research_skills_codex_memory_search",
        ],
    }


__all__ = [
    "is_academic_research_skills_codex_available",
    "academic_research_skills_codex_memory_add",
    "academic_research_skills_codex_memory_search",
    "academic_research_skills_codex_get_info",
]

if _ACADEMIC_RESEARCH_SKILLS_CODEX_AVAILABLE:
    _logger.info("academic-research-skills-codex adapter configured")
else:
    _logger.debug("academic-research-skills-codex adapter not configured")
