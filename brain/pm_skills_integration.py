"""pm-skills integration for OKTIMAS.

pm-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/phuryn/pm-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PM_SKILLS_URL',)
_PM_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PM_SKILLS_ENDPOINT = _val
        break
_PM_SKILLS_AVAILABLE = bool(_PM_SKILLS_ENDPOINT)
_PM_SKILLS_IMPORT_ERROR = None if _PM_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pm-skills adapter"
)


_logger = logging.getLogger("oktimas.pm_skills")


def is_pm_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PM_SKILLS_AVAILABLE


def pm_skills_memory_add(text: str, namespace: str = "pm_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the pm-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pm_skills_memory_search(query: str, namespace: str = "pm_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for pm-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pm_skills_get_info() -> dict:
    """Return pm-skills integration info for discovery/registry."""
    return {
        "name": "pm-skills",
        "repo": "https://github.com/phuryn/pm-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _PM_SKILLS_AVAILABLE,
        "load_error": _PM_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pm_skills_available",
            "pm_skills_memory_add",
            "pm_skills_memory_search",
        ],
    }


__all__ = [
    "is_pm_skills_available",
    "pm_skills_memory_add",
    "pm_skills_memory_search",
    "pm_skills_get_info",
]

if _PM_SKILLS_AVAILABLE:
    _logger.info("pm-skills adapter configured")
else:
    _logger.debug("pm-skills adapter not configured")
