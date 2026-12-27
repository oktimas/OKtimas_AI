"""mattpocock/skills integration for OKTIMAS.

mattpocock/skills (unverified) [1238] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mattpocock/skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SKILLS_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SKILLS_2_ENDPOINT = _val
        break
_SKILLS_2_AVAILABLE = bool(_SKILLS_2_ENDPOINT)
_SKILLS_2_IMPORT_ERROR = None if _SKILLS_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mattpocock/skills adapter"
)


_logger = logging.getLogger("oktimas.skills_2")


def is_skills_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SKILLS_2_AVAILABLE


def skills_2_memory_add(text: str, namespace: str = "skills_2") -> str:
    """Store a note in the OKTIMAS memory layer under the mattpocock/skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skills_2_memory_search(query: str, namespace: str = "skills_2", k: int = 3) -> list:
    """Search OKTIMAS memory for mattpocock/skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skills_2_get_info() -> dict:
    """Return mattpocock/skills integration info for discovery/registry."""
    return {
        "name": "mattpocock/skills",
        "repo": "https://github.com/mattpocock/skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _SKILLS_2_AVAILABLE,
        "load_error": _SKILLS_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_skills_2_available",
            "skills_2_memory_add",
            "skills_2_memory_search",
        ],
    }


__all__ = [
    "is_skills_2_available",
    "skills_2_memory_add",
    "skills_2_memory_search",
    "skills_2_get_info",
]

if _SKILLS_2_AVAILABLE:
    _logger.info("mattpocock/skills adapter configured")
else:
    _logger.debug("mattpocock/skills adapter not configured")
