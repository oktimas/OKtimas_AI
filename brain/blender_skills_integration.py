"""blender-skills integration for OKTIMAS.

blender-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/arjun988/blender-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BLENDER_SKILLS_URL',)
_BLENDER_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLENDER_SKILLS_ENDPOINT = _val
        break
_BLENDER_SKILLS_AVAILABLE = bool(_BLENDER_SKILLS_ENDPOINT)
_BLENDER_SKILLS_IMPORT_ERROR = None if _BLENDER_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the blender-skills adapter"
)


_logger = logging.getLogger("oktimas.blender_skills")


def is_blender_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLENDER_SKILLS_AVAILABLE


def blender_skills_memory_add(text: str, namespace: str = "blender_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the blender-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def blender_skills_memory_search(query: str, namespace: str = "blender_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for blender-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def blender_skills_get_info() -> dict:
    """Return blender-skills integration info for discovery/registry."""
    return {
        "name": "blender-skills",
        "repo": "https://github.com/arjun988/blender-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _BLENDER_SKILLS_AVAILABLE,
        "load_error": _BLENDER_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_blender_skills_available",
            "blender_skills_memory_add",
            "blender_skills_memory_search",
        ],
    }


__all__ = [
    "is_blender_skills_available",
    "blender_skills_memory_add",
    "blender_skills_memory_search",
    "blender_skills_get_info",
]

if _BLENDER_SKILLS_AVAILABLE:
    _logger.info("blender-skills adapter configured")
else:
    _logger.debug("blender-skills adapter not configured")
