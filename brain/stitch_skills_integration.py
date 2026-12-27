"""stitch-skills integration for OKTIMAS.

stitch-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-labs-code/stitch-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STITCH_SKILLS_URL',)
_STITCH_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STITCH_SKILLS_ENDPOINT = _val
        break
_STITCH_SKILLS_AVAILABLE = bool(_STITCH_SKILLS_ENDPOINT)
_STITCH_SKILLS_IMPORT_ERROR = None if _STITCH_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the stitch-skills adapter"
)


_logger = logging.getLogger("oktimas.stitch_skills")


def is_stitch_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STITCH_SKILLS_AVAILABLE


def stitch_skills_memory_add(text: str, namespace: str = "stitch_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the stitch-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stitch_skills_memory_search(query: str, namespace: str = "stitch_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for stitch-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stitch_skills_get_info() -> dict:
    """Return stitch-skills integration info for discovery/registry."""
    return {
        "name": "stitch-skills",
        "repo": "https://github.com/google-labs-code/stitch-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _STITCH_SKILLS_AVAILABLE,
        "load_error": _STITCH_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stitch_skills_available",
            "stitch_skills_memory_add",
            "stitch_skills_memory_search",
        ],
    }


__all__ = [
    "is_stitch_skills_available",
    "stitch_skills_memory_add",
    "stitch_skills_memory_search",
    "stitch_skills_get_info",
]

if _STITCH_SKILLS_AVAILABLE:
    _logger.info("stitch-skills adapter configured")
else:
    _logger.debug("stitch-skills adapter not configured")
