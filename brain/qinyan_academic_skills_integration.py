"""qinyan-academic-skills integration for OKTIMAS.

qinyan-academic-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LeonChaoX/qinyan-academic-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QINYAN_ACADEMIC_SKILLS_URL',)
_QINYAN_ACADEMIC_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QINYAN_ACADEMIC_SKILLS_ENDPOINT = _val
        break
_QINYAN_ACADEMIC_SKILLS_AVAILABLE = bool(_QINYAN_ACADEMIC_SKILLS_ENDPOINT)
_QINYAN_ACADEMIC_SKILLS_IMPORT_ERROR = None if _QINYAN_ACADEMIC_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the qinyan-academic-skills adapter"
)


_logger = logging.getLogger("oktimas.qinyan_academic_skills")


def is_qinyan_academic_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QINYAN_ACADEMIC_SKILLS_AVAILABLE


def qinyan_academic_skills_memory_add(text: str, namespace: str = "qinyan_academic_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the qinyan-academic-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qinyan_academic_skills_memory_search(query: str, namespace: str = "qinyan_academic_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for qinyan-academic-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qinyan_academic_skills_get_info() -> dict:
    """Return qinyan-academic-skills integration info for discovery/registry."""
    return {
        "name": "qinyan-academic-skills",
        "repo": "https://github.com/LeonChaoX/qinyan-academic-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _QINYAN_ACADEMIC_SKILLS_AVAILABLE,
        "load_error": _QINYAN_ACADEMIC_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qinyan_academic_skills_available",
            "qinyan_academic_skills_memory_add",
            "qinyan_academic_skills_memory_search",
        ],
    }


__all__ = [
    "is_qinyan_academic_skills_available",
    "qinyan_academic_skills_memory_add",
    "qinyan_academic_skills_memory_search",
    "qinyan_academic_skills_get_info",
]

if _QINYAN_ACADEMIC_SKILLS_AVAILABLE:
    _logger.info("qinyan-academic-skills adapter configured")
else:
    _logger.debug("qinyan-academic-skills adapter not configured")
