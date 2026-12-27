"""skills integration for OKTIMAS.

skills (unverified) [1314] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anthropics/skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SKILLS_3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SKILLS_3_ENDPOINT = _val
        break
_SKILLS_3_AVAILABLE = bool(_SKILLS_3_ENDPOINT)
_SKILLS_3_IMPORT_ERROR = None if _SKILLS_3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the skills adapter"
)


_logger = logging.getLogger("oktimas.skills_3")


def is_skills_3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SKILLS_3_AVAILABLE


def skills_3_memory_add(text: str, namespace: str = "skills_3") -> str:
    """Store a note in the OKTIMAS memory layer under the skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skills_3_memory_search(query: str, namespace: str = "skills_3", k: int = 3) -> list:
    """Search OKTIMAS memory for skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skills_3_get_info() -> dict:
    """Return skills integration info for discovery/registry."""
    return {
        "name": "skills",
        "repo": "https://github.com/anthropics/skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _SKILLS_3_AVAILABLE,
        "load_error": _SKILLS_3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_skills_3_available",
            "skills_3_memory_add",
            "skills_3_memory_search",
        ],
    }


__all__ = [
    "is_skills_3_available",
    "skills_3_memory_add",
    "skills_3_memory_search",
    "skills_3_get_info",
]

if _SKILLS_3_AVAILABLE:
    _logger.info("skills adapter configured")
else:
    _logger.debug("skills adapter not configured")
