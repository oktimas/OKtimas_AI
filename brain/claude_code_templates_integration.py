"""Claude Code Templates integration for OKTIMAS.

Claude Code Templates (unverified) [626] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/davila7/claude-code-templates

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_CODE_TEMPLATES_URL',)
_CLAUDE_CODE_TEMPLATES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_CODE_TEMPLATES_ENDPOINT = _val
        break
_CLAUDE_CODE_TEMPLATES_AVAILABLE = bool(_CLAUDE_CODE_TEMPLATES_ENDPOINT)
_CLAUDE_CODE_TEMPLATES_IMPORT_ERROR = None if _CLAUDE_CODE_TEMPLATES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Claude Code Templates adapter"
)


_logger = logging.getLogger("oktimas.claude_code_templates")


def is_claude_code_templates_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_CODE_TEMPLATES_AVAILABLE


def claude_code_templates_memory_add(text: str, namespace: str = "claude_code_templates") -> str:
    """Store a note in the OKTIMAS memory layer under the Claude Code Templates namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_code_templates_memory_search(query: str, namespace: str = "claude_code_templates", k: int = 3) -> list:
    """Search OKTIMAS memory for Claude Code Templates notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_code_templates_get_info() -> dict:
    """Return Claude Code Templates integration info for discovery/registry."""
    return {
        "name": "Claude Code Templates",
        "repo": "https://github.com/davila7/claude-code-templates",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_CODE_TEMPLATES_AVAILABLE,
        "load_error": _CLAUDE_CODE_TEMPLATES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_code_templates_available",
            "claude_code_templates_memory_add",
            "claude_code_templates_memory_search",
        ],
    }


__all__ = [
    "is_claude_code_templates_available",
    "claude_code_templates_memory_add",
    "claude_code_templates_memory_search",
    "claude_code_templates_get_info",
]

if _CLAUDE_CODE_TEMPLATES_AVAILABLE:
    _logger.info("Claude Code Templates adapter configured")
else:
    _logger.debug("Claude Code Templates adapter not configured")
