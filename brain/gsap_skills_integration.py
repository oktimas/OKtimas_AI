"""gsap-skills integration for OKTIMAS.

gsap-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/greensock/gsap-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GSAP_SKILLS_URL',)
_GSAP_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GSAP_SKILLS_ENDPOINT = _val
        break
_GSAP_SKILLS_AVAILABLE = bool(_GSAP_SKILLS_ENDPOINT)
_GSAP_SKILLS_IMPORT_ERROR = None if _GSAP_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gsap-skills adapter"
)


_logger = logging.getLogger("oktimas.gsap_skills")


def is_gsap_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GSAP_SKILLS_AVAILABLE


def gsap_skills_memory_add(text: str, namespace: str = "gsap_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the gsap-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gsap_skills_memory_search(query: str, namespace: str = "gsap_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for gsap-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gsap_skills_get_info() -> dict:
    """Return gsap-skills integration info for discovery/registry."""
    return {
        "name": "gsap-skills",
        "repo": "https://github.com/greensock/gsap-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _GSAP_SKILLS_AVAILABLE,
        "load_error": _GSAP_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gsap_skills_available",
            "gsap_skills_memory_add",
            "gsap_skills_memory_search",
        ],
    }


__all__ = [
    "is_gsap_skills_available",
    "gsap_skills_memory_add",
    "gsap_skills_memory_search",
    "gsap_skills_get_info",
]

if _GSAP_SKILLS_AVAILABLE:
    _logger.info("gsap-skills adapter configured")
else:
    _logger.debug("gsap-skills adapter not configured")
