"""claude-agents-library integration for OKTIMAS.

claude-agents-library (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aiagentskit/claude-agents-library

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_AGENTS_LIBRARY_URL',)
_CLAUDE_AGENTS_LIBRARY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_AGENTS_LIBRARY_ENDPOINT = _val
        break
_CLAUDE_AGENTS_LIBRARY_AVAILABLE = bool(_CLAUDE_AGENTS_LIBRARY_ENDPOINT)
_CLAUDE_AGENTS_LIBRARY_IMPORT_ERROR = None if _CLAUDE_AGENTS_LIBRARY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claude-agents-library adapter"
)


_logger = logging.getLogger("oktimas.claude_agents_library")


def is_claude_agents_library_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_AGENTS_LIBRARY_AVAILABLE


def claude_agents_library_memory_add(text: str, namespace: str = "claude_agents_library") -> str:
    """Store a note in the OKTIMAS memory layer under the claude-agents-library namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_agents_library_memory_search(query: str, namespace: str = "claude_agents_library", k: int = 3) -> list:
    """Search OKTIMAS memory for claude-agents-library notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_agents_library_get_info() -> dict:
    """Return claude-agents-library integration info for discovery/registry."""
    return {
        "name": "claude-agents-library",
        "repo": "https://github.com/aiagentskit/claude-agents-library",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_AGENTS_LIBRARY_AVAILABLE,
        "load_error": _CLAUDE_AGENTS_LIBRARY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_agents_library_available",
            "claude_agents_library_memory_add",
            "claude_agents_library_memory_search",
        ],
    }


__all__ = [
    "is_claude_agents_library_available",
    "claude_agents_library_memory_add",
    "claude_agents_library_memory_search",
    "claude_agents_library_get_info",
]

if _CLAUDE_AGENTS_LIBRARY_AVAILABLE:
    _logger.info("claude-agents-library adapter configured")
else:
    _logger.debug("claude-agents-library adapter not configured")
