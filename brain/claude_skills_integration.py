"""claude-skills integration for OKTIMAS.

claude-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alirezarezvani/claude-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_SKILLS_URL',)
_CLAUDE_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_SKILLS_ENDPOINT = _val
        break
_CLAUDE_SKILLS_AVAILABLE = bool(_CLAUDE_SKILLS_ENDPOINT)
_CLAUDE_SKILLS_IMPORT_ERROR = None if _CLAUDE_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claude-skills adapter"
)


_logger = logging.getLogger("oktimas.claude_skills")


def is_claude_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_SKILLS_AVAILABLE


def claude_skills_memory_add(text: str, namespace: str = "claude_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the claude-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_skills_memory_search(query: str, namespace: str = "claude_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for claude-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_skills_get_info() -> dict:
    """Return claude-skills integration info for discovery/registry."""
    return {
        "name": "claude-skills",
        "repo": "https://github.com/alirezarezvani/claude-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_SKILLS_AVAILABLE,
        "load_error": _CLAUDE_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_skills_available",
            "claude_skills_memory_add",
            "claude_skills_memory_search",
        ],
    }


__all__ = [
    "is_claude_skills_available",
    "claude_skills_memory_add",
    "claude_skills_memory_search",
    "claude_skills_get_info",
]

if _CLAUDE_SKILLS_AVAILABLE:
    _logger.info("claude-skills adapter configured")
else:
    _logger.debug("claude-skills adapter not configured")
