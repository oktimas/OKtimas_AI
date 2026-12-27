"""marketing-engineering-skills integration for OKTIMAS.

marketing-engineering-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ryze-ai-adgent/marketing-engineering-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MARKETING_ENGINEERING_SKILLS_URL',)
_MARKETING_ENGINEERING_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MARKETING_ENGINEERING_SKILLS_ENDPOINT = _val
        break
_MARKETING_ENGINEERING_SKILLS_AVAILABLE = bool(_MARKETING_ENGINEERING_SKILLS_ENDPOINT)
_MARKETING_ENGINEERING_SKILLS_IMPORT_ERROR = None if _MARKETING_ENGINEERING_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the marketing-engineering-skills adapter"
)


_logger = logging.getLogger("oktimas.marketing_engineering_skills")


def is_marketing_engineering_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MARKETING_ENGINEERING_SKILLS_AVAILABLE


def marketing_engineering_skills_memory_add(text: str, namespace: str = "marketing_engineering_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the marketing-engineering-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def marketing_engineering_skills_memory_search(query: str, namespace: str = "marketing_engineering_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for marketing-engineering-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def marketing_engineering_skills_get_info() -> dict:
    """Return marketing-engineering-skills integration info for discovery/registry."""
    return {
        "name": "marketing-engineering-skills",
        "repo": "https://github.com/ryze-ai-adgent/marketing-engineering-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _MARKETING_ENGINEERING_SKILLS_AVAILABLE,
        "load_error": _MARKETING_ENGINEERING_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_marketing_engineering_skills_available",
            "marketing_engineering_skills_memory_add",
            "marketing_engineering_skills_memory_search",
        ],
    }


__all__ = [
    "is_marketing_engineering_skills_available",
    "marketing_engineering_skills_memory_add",
    "marketing_engineering_skills_memory_search",
    "marketing_engineering_skills_get_info",
]

if _MARKETING_ENGINEERING_SKILLS_AVAILABLE:
    _logger.info("marketing-engineering-skills adapter configured")
else:
    _logger.debug("marketing-engineering-skills adapter not configured")
