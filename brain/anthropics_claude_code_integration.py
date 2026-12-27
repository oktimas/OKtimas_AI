"""claude-code integration for OKTIMAS.

claude-code (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anthropics/claude-code

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANTHROPICS_CLAUDE_CODE_URL',)
_ANTHROPICS_CLAUDE_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANTHROPICS_CLAUDE_CODE_ENDPOINT = _val
        break
_ANTHROPICS_CLAUDE_CODE_AVAILABLE = bool(_ANTHROPICS_CLAUDE_CODE_ENDPOINT)
_ANTHROPICS_CLAUDE_CODE_IMPORT_ERROR = None if _ANTHROPICS_CLAUDE_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claude-code adapter"
)


_logger = logging.getLogger("oktimas.anthropics_claude_code")


def is_anthropics_claude_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANTHROPICS_CLAUDE_CODE_AVAILABLE


def anthropics_claude_code_memory_add(text: str, namespace: str = "anthropics_claude_code") -> str:
    """Store a note in the OKTIMAS memory layer under the claude-code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anthropics_claude_code_memory_search(query: str, namespace: str = "anthropics_claude_code", k: int = 3) -> list:
    """Search OKTIMAS memory for claude-code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anthropics_claude_code_get_info() -> dict:
    """Return claude-code integration info for discovery/registry."""
    return {
        "name": "claude-code",
        "repo": "https://github.com/anthropics/claude-code",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _ANTHROPICS_CLAUDE_CODE_AVAILABLE,
        "load_error": _ANTHROPICS_CLAUDE_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anthropics_claude_code_available",
            "anthropics_claude_code_memory_add",
            "anthropics_claude_code_memory_search",
        ],
    }


__all__ = [
    "is_anthropics_claude_code_available",
    "anthropics_claude_code_memory_add",
    "anthropics_claude_code_memory_search",
    "anthropics_claude_code_get_info",
]

if _ANTHROPICS_CLAUDE_CODE_AVAILABLE:
    _logger.info("claude-code adapter configured")
else:
    _logger.debug("claude-code adapter not configured")
