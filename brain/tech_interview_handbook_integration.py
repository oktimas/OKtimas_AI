"""tech-interview-handbook integration for OKTIMAS.

tech-interview-handbook (unverified) [1343] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yangshun/tech-interview-handbook

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TECH_INTERVIEW_HANDBOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TECH_INTERVIEW_HANDBOOK_ENDPOINT = _val
        break
_TECH_INTERVIEW_HANDBOOK_AVAILABLE = bool(_TECH_INTERVIEW_HANDBOOK_ENDPOINT)
_TECH_INTERVIEW_HANDBOOK_IMPORT_ERROR = None if _TECH_INTERVIEW_HANDBOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tech-interview-handbook adapter"
)


_logger = logging.getLogger("oktimas.tech_interview_handbook")


def is_tech_interview_handbook_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TECH_INTERVIEW_HANDBOOK_AVAILABLE


def tech_interview_handbook_memory_add(text: str, namespace: str = "tech_interview_handbook") -> str:
    """Store a note in the OKTIMAS memory layer under the tech-interview-handbook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tech_interview_handbook_memory_search(query: str, namespace: str = "tech_interview_handbook", k: int = 3) -> list:
    """Search OKTIMAS memory for tech-interview-handbook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tech_interview_handbook_get_info() -> dict:
    """Return tech-interview-handbook integration info for discovery/registry."""
    return {
        "name": "tech-interview-handbook",
        "repo": "https://github.com/yangshun/tech-interview-handbook",
        "license": "unverified",
        "kind": "adapter",
        "available": _TECH_INTERVIEW_HANDBOOK_AVAILABLE,
        "load_error": _TECH_INTERVIEW_HANDBOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tech_interview_handbook_available",
            "tech_interview_handbook_memory_add",
            "tech_interview_handbook_memory_search",
        ],
    }


__all__ = [
    "is_tech_interview_handbook_available",
    "tech_interview_handbook_memory_add",
    "tech_interview_handbook_memory_search",
    "tech_interview_handbook_get_info",
]

if _TECH_INTERVIEW_HANDBOOK_AVAILABLE:
    _logger.info("tech-interview-handbook adapter configured")
else:
    _logger.debug("tech-interview-handbook adapter not configured")
