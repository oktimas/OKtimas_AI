"""scientific-agent-skills integration for OKTIMAS.

scientific-agent-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/K-Dense-AI/scientific-agent-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCIENTIFIC_AGENT_SKILLS_URL',)
_SCIENTIFIC_AGENT_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCIENTIFIC_AGENT_SKILLS_ENDPOINT = _val
        break
_SCIENTIFIC_AGENT_SKILLS_AVAILABLE = bool(_SCIENTIFIC_AGENT_SKILLS_ENDPOINT)
_SCIENTIFIC_AGENT_SKILLS_IMPORT_ERROR = None if _SCIENTIFIC_AGENT_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the scientific-agent-skills adapter"
)


_logger = logging.getLogger("oktimas.scientific_agent_skills")


def is_scientific_agent_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCIENTIFIC_AGENT_SKILLS_AVAILABLE


def scientific_agent_skills_memory_add(text: str, namespace: str = "scientific_agent_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the scientific-agent-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scientific_agent_skills_memory_search(query: str, namespace: str = "scientific_agent_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for scientific-agent-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scientific_agent_skills_get_info() -> dict:
    """Return scientific-agent-skills integration info for discovery/registry."""
    return {
        "name": "scientific-agent-skills",
        "repo": "https://github.com/K-Dense-AI/scientific-agent-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCIENTIFIC_AGENT_SKILLS_AVAILABLE,
        "load_error": _SCIENTIFIC_AGENT_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scientific_agent_skills_available",
            "scientific_agent_skills_memory_add",
            "scientific_agent_skills_memory_search",
        ],
    }


__all__ = [
    "is_scientific_agent_skills_available",
    "scientific_agent_skills_memory_add",
    "scientific_agent_skills_memory_search",
    "scientific_agent_skills_get_info",
]

if _SCIENTIFIC_AGENT_SKILLS_AVAILABLE:
    _logger.info("scientific-agent-skills adapter configured")
else:
    _logger.debug("scientific-agent-skills adapter not configured")
