"""claude-context integration for OKTIMAS.

claude-context (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zilliztech/claude-context

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZILLIZTECH_CLAUDE_CONTEXT_URL',)
_ZILLIZTECH_CLAUDE_CONTEXT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZILLIZTECH_CLAUDE_CONTEXT_ENDPOINT = _val
        break
_ZILLIZTECH_CLAUDE_CONTEXT_AVAILABLE = bool(_ZILLIZTECH_CLAUDE_CONTEXT_ENDPOINT)
_ZILLIZTECH_CLAUDE_CONTEXT_IMPORT_ERROR = None if _ZILLIZTECH_CLAUDE_CONTEXT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claude-context adapter"
)


_logger = logging.getLogger("oktimas.zilliztech_claude_context")


def is_zilliztech_claude_context_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZILLIZTECH_CLAUDE_CONTEXT_AVAILABLE


def zilliztech_claude_context_memory_add(text: str, namespace: str = "zilliztech_claude_context") -> str:
    """Store a note in the OKTIMAS memory layer under the claude-context namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zilliztech_claude_context_memory_search(query: str, namespace: str = "zilliztech_claude_context", k: int = 3) -> list:
    """Search OKTIMAS memory for claude-context notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zilliztech_claude_context_get_info() -> dict:
    """Return claude-context integration info for discovery/registry."""
    return {
        "name": "claude-context",
        "repo": "https://github.com/zilliztech/claude-context",
        "license": "MIT",
        "kind": "adapter",
        "available": _ZILLIZTECH_CLAUDE_CONTEXT_AVAILABLE,
        "load_error": _ZILLIZTECH_CLAUDE_CONTEXT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zilliztech_claude_context_available",
            "zilliztech_claude_context_memory_add",
            "zilliztech_claude_context_memory_search",
        ],
    }


__all__ = [
    "is_zilliztech_claude_context_available",
    "zilliztech_claude_context_memory_add",
    "zilliztech_claude_context_memory_search",
    "zilliztech_claude_context_get_info",
]

if _ZILLIZTECH_CLAUDE_CONTEXT_AVAILABLE:
    _logger.info("claude-context adapter configured")
else:
    _logger.debug("claude-context adapter not configured")
