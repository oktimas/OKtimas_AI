"""claude-legal-skill integration for OKTIMAS.

claude-legal-skill (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/evolsb/claude-legal-skill

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_LEGAL_SKILL_URL',)
_CLAUDE_LEGAL_SKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_LEGAL_SKILL_ENDPOINT = _val
        break
_CLAUDE_LEGAL_SKILL_AVAILABLE = bool(_CLAUDE_LEGAL_SKILL_ENDPOINT)
_CLAUDE_LEGAL_SKILL_IMPORT_ERROR = None if _CLAUDE_LEGAL_SKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claude-legal-skill adapter"
)


_logger = logging.getLogger("oktimas.claude_legal_skill")


def is_claude_legal_skill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_LEGAL_SKILL_AVAILABLE


def claude_legal_skill_memory_add(text: str, namespace: str = "claude_legal_skill") -> str:
    """Store a note in the OKTIMAS memory layer under the claude-legal-skill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_legal_skill_memory_search(query: str, namespace: str = "claude_legal_skill", k: int = 3) -> list:
    """Search OKTIMAS memory for claude-legal-skill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_legal_skill_get_info() -> dict:
    """Return claude-legal-skill integration info for discovery/registry."""
    return {
        "name": "claude-legal-skill",
        "repo": "https://github.com/evolsb/claude-legal-skill",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_LEGAL_SKILL_AVAILABLE,
        "load_error": _CLAUDE_LEGAL_SKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_legal_skill_available",
            "claude_legal_skill_memory_add",
            "claude_legal_skill_memory_search",
        ],
    }


__all__ = [
    "is_claude_legal_skill_available",
    "claude_legal_skill_memory_add",
    "claude_legal_skill_memory_search",
    "claude_legal_skill_get_info",
]

if _CLAUDE_LEGAL_SKILL_AVAILABLE:
    _logger.info("claude-legal-skill adapter configured")
else:
    _logger.debug("claude-legal-skill adapter not configured")
