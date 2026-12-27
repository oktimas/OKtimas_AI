"""Claude-Memory-Compiler integration for OKTIMAS.

Claude-Memory-Compiler (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coleam00/claude-memory-compiler

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_MEMORY_COMPILER_URL',)
_CLAUDE_MEMORY_COMPILER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_MEMORY_COMPILER_ENDPOINT = _val
        break
_CLAUDE_MEMORY_COMPILER_AVAILABLE = bool(_CLAUDE_MEMORY_COMPILER_ENDPOINT)
_CLAUDE_MEMORY_COMPILER_IMPORT_ERROR = None if _CLAUDE_MEMORY_COMPILER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Claude-Memory-Compiler adapter"
)


_logger = logging.getLogger("oktimas.claude_memory_compiler")


def is_claude_memory_compiler_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_MEMORY_COMPILER_AVAILABLE


def claude_memory_compiler_memory_add(text: str, namespace: str = "claude_memory_compiler") -> str:
    """Store a note in the OKTIMAS memory layer under the Claude-Memory-Compiler namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_memory_compiler_memory_search(query: str, namespace: str = "claude_memory_compiler", k: int = 3) -> list:
    """Search OKTIMAS memory for Claude-Memory-Compiler notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_memory_compiler_get_info() -> dict:
    """Return Claude-Memory-Compiler integration info for discovery/registry."""
    return {
        "name": "Claude-Memory-Compiler",
        "repo": "https://github.com/coleam00/claude-memory-compiler",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_MEMORY_COMPILER_AVAILABLE,
        "load_error": _CLAUDE_MEMORY_COMPILER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_memory_compiler_available",
            "claude_memory_compiler_memory_add",
            "claude_memory_compiler_memory_search",
        ],
    }


__all__ = [
    "is_claude_memory_compiler_available",
    "claude_memory_compiler_memory_add",
    "claude_memory_compiler_memory_search",
    "claude_memory_compiler_get_info",
]

if _CLAUDE_MEMORY_COMPILER_AVAILABLE:
    _logger.info("Claude-Memory-Compiler adapter configured")
else:
    _logger.debug("Claude-Memory-Compiler adapter not configured")
