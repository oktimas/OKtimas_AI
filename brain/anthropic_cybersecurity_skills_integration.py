"""Anthropic-Cybersecurity-Skills integration for OKTIMAS.

Anthropic-Cybersecurity-Skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mukul975/anthropic-cybersecurity-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANTHROPIC_CYBERSECURITY_SKILLS_URL',)
_ANTHROPIC_CYBERSECURITY_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANTHROPIC_CYBERSECURITY_SKILLS_ENDPOINT = _val
        break
_ANTHROPIC_CYBERSECURITY_SKILLS_AVAILABLE = bool(_ANTHROPIC_CYBERSECURITY_SKILLS_ENDPOINT)
_ANTHROPIC_CYBERSECURITY_SKILLS_IMPORT_ERROR = None if _ANTHROPIC_CYBERSECURITY_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Anthropic-Cybersecurity-Skills adapter"
)


_logger = logging.getLogger("oktimas.anthropic_cybersecurity_skills")


def is_anthropic_cybersecurity_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANTHROPIC_CYBERSECURITY_SKILLS_AVAILABLE


def anthropic_cybersecurity_skills_memory_add(text: str, namespace: str = "anthropic_cybersecurity_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the Anthropic-Cybersecurity-Skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anthropic_cybersecurity_skills_memory_search(query: str, namespace: str = "anthropic_cybersecurity_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for Anthropic-Cybersecurity-Skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anthropic_cybersecurity_skills_get_info() -> dict:
    """Return Anthropic-Cybersecurity-Skills integration info for discovery/registry."""
    return {
        "name": "Anthropic-Cybersecurity-Skills",
        "repo": "https://github.com/mukul975/anthropic-cybersecurity-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANTHROPIC_CYBERSECURITY_SKILLS_AVAILABLE,
        "load_error": _ANTHROPIC_CYBERSECURITY_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anthropic_cybersecurity_skills_available",
            "anthropic_cybersecurity_skills_memory_add",
            "anthropic_cybersecurity_skills_memory_search",
        ],
    }


__all__ = [
    "is_anthropic_cybersecurity_skills_available",
    "anthropic_cybersecurity_skills_memory_add",
    "anthropic_cybersecurity_skills_memory_search",
    "anthropic_cybersecurity_skills_get_info",
]

if _ANTHROPIC_CYBERSECURITY_SKILLS_AVAILABLE:
    _logger.info("Anthropic-Cybersecurity-Skills adapter configured")
else:
    _logger.debug("Anthropic-Cybersecurity-Skills adapter not configured")
