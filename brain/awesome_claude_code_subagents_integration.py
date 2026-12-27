"""Awesome Claude Code Subagents integration for OKTIMAS.

Awesome Claude Code Subagents (unverified) [628] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/VoltAgent/awesome-claude-code-subagents

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_CLAUDE_CODE_SUBAGENTS_URL',)
_AWESOME_CLAUDE_CODE_SUBAGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_CLAUDE_CODE_SUBAGENTS_ENDPOINT = _val
        break
_AWESOME_CLAUDE_CODE_SUBAGENTS_AVAILABLE = bool(_AWESOME_CLAUDE_CODE_SUBAGENTS_ENDPOINT)
_AWESOME_CLAUDE_CODE_SUBAGENTS_IMPORT_ERROR = None if _AWESOME_CLAUDE_CODE_SUBAGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Awesome Claude Code Subagents adapter"
)


_logger = logging.getLogger("oktimas.awesome_claude_code_subagents")


def is_awesome_claude_code_subagents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_CLAUDE_CODE_SUBAGENTS_AVAILABLE


def awesome_claude_code_subagents_memory_add(text: str, namespace: str = "awesome_claude_code_subagents") -> str:
    """Store a note in the OKTIMAS memory layer under the Awesome Claude Code Subagents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_claude_code_subagents_memory_search(query: str, namespace: str = "awesome_claude_code_subagents", k: int = 3) -> list:
    """Search OKTIMAS memory for Awesome Claude Code Subagents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_claude_code_subagents_get_info() -> dict:
    """Return Awesome Claude Code Subagents integration info for discovery/registry."""
    return {
        "name": "Awesome Claude Code Subagents",
        "repo": "https://github.com/VoltAgent/awesome-claude-code-subagents",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_CLAUDE_CODE_SUBAGENTS_AVAILABLE,
        "load_error": _AWESOME_CLAUDE_CODE_SUBAGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_claude_code_subagents_available",
            "awesome_claude_code_subagents_memory_add",
            "awesome_claude_code_subagents_memory_search",
        ],
    }


__all__ = [
    "is_awesome_claude_code_subagents_available",
    "awesome_claude_code_subagents_memory_add",
    "awesome_claude_code_subagents_memory_search",
    "awesome_claude_code_subagents_get_info",
]

if _AWESOME_CLAUDE_CODE_SUBAGENTS_AVAILABLE:
    _logger.info("Awesome Claude Code Subagents adapter configured")
else:
    _logger.debug("Awesome Claude Code Subagents adapter not configured")
