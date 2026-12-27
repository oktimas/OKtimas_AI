"""agentic-awesome-skills integration for OKTIMAS.

agentic-awesome-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sickn33/agentic-awesome-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTIC_AWESOME_SKILLS_URL',)
_AGENTIC_AWESOME_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTIC_AWESOME_SKILLS_ENDPOINT = _val
        break
_AGENTIC_AWESOME_SKILLS_AVAILABLE = bool(_AGENTIC_AWESOME_SKILLS_ENDPOINT)
_AGENTIC_AWESOME_SKILLS_IMPORT_ERROR = None if _AGENTIC_AWESOME_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agentic-awesome-skills adapter"
)


_logger = logging.getLogger("oktimas.agentic_awesome_skills")


def is_agentic_awesome_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTIC_AWESOME_SKILLS_AVAILABLE


def agentic_awesome_skills_memory_add(text: str, namespace: str = "agentic_awesome_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the agentic-awesome-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentic_awesome_skills_memory_search(query: str, namespace: str = "agentic_awesome_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for agentic-awesome-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentic_awesome_skills_get_info() -> dict:
    """Return agentic-awesome-skills integration info for discovery/registry."""
    return {
        "name": "agentic-awesome-skills",
        "repo": "https://github.com/sickn33/agentic-awesome-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTIC_AWESOME_SKILLS_AVAILABLE,
        "load_error": _AGENTIC_AWESOME_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentic_awesome_skills_available",
            "agentic_awesome_skills_memory_add",
            "agentic_awesome_skills_memory_search",
        ],
    }


__all__ = [
    "is_agentic_awesome_skills_available",
    "agentic_awesome_skills_memory_add",
    "agentic_awesome_skills_memory_search",
    "agentic_awesome_skills_get_info",
]

if _AGENTIC_AWESOME_SKILLS_AVAILABLE:
    _logger.info("agentic-awesome-skills adapter configured")
else:
    _logger.debug("agentic-awesome-skills adapter not configured")
