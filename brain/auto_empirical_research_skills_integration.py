"""Auto-Empirical-Research-Skills integration for OKTIMAS.

Auto-Empirical-Research-Skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/brycewang-stanford/auto-empirical-research-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTO_EMPIRICAL_RESEARCH_SKILLS_URL',)
_AUTO_EMPIRICAL_RESEARCH_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTO_EMPIRICAL_RESEARCH_SKILLS_ENDPOINT = _val
        break
_AUTO_EMPIRICAL_RESEARCH_SKILLS_AVAILABLE = bool(_AUTO_EMPIRICAL_RESEARCH_SKILLS_ENDPOINT)
_AUTO_EMPIRICAL_RESEARCH_SKILLS_IMPORT_ERROR = None if _AUTO_EMPIRICAL_RESEARCH_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Auto-Empirical-Research-Skills adapter"
)


_logger = logging.getLogger("oktimas.auto_empirical_research_skills")


def is_auto_empirical_research_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTO_EMPIRICAL_RESEARCH_SKILLS_AVAILABLE


def auto_empirical_research_skills_memory_add(text: str, namespace: str = "auto_empirical_research_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the Auto-Empirical-Research-Skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def auto_empirical_research_skills_memory_search(query: str, namespace: str = "auto_empirical_research_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for Auto-Empirical-Research-Skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def auto_empirical_research_skills_get_info() -> dict:
    """Return Auto-Empirical-Research-Skills integration info for discovery/registry."""
    return {
        "name": "Auto-Empirical-Research-Skills",
        "repo": "https://github.com/brycewang-stanford/auto-empirical-research-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTO_EMPIRICAL_RESEARCH_SKILLS_AVAILABLE,
        "load_error": _AUTO_EMPIRICAL_RESEARCH_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_auto_empirical_research_skills_available",
            "auto_empirical_research_skills_memory_add",
            "auto_empirical_research_skills_memory_search",
        ],
    }


__all__ = [
    "is_auto_empirical_research_skills_available",
    "auto_empirical_research_skills_memory_add",
    "auto_empirical_research_skills_memory_search",
    "auto_empirical_research_skills_get_info",
]

if _AUTO_EMPIRICAL_RESEARCH_SKILLS_AVAILABLE:
    _logger.info("Auto-Empirical-Research-Skills adapter configured")
else:
    _logger.debug("Auto-Empirical-Research-Skills adapter not configured")
