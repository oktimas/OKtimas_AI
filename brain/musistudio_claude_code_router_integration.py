"""claude-code-router integration for OKTIMAS.

claude-code-router (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/musistudio/claude-code-router

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MUSISTUDIO_CLAUDE_CODE_ROUTER_URL',)
_MUSISTUDIO_CLAUDE_CODE_ROUTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MUSISTUDIO_CLAUDE_CODE_ROUTER_ENDPOINT = _val
        break
_MUSISTUDIO_CLAUDE_CODE_ROUTER_AVAILABLE = bool(_MUSISTUDIO_CLAUDE_CODE_ROUTER_ENDPOINT)
_MUSISTUDIO_CLAUDE_CODE_ROUTER_IMPORT_ERROR = None if _MUSISTUDIO_CLAUDE_CODE_ROUTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claude-code-router adapter"
)


_logger = logging.getLogger("oktimas.musistudio_claude_code_router")


def is_musistudio_claude_code_router_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MUSISTUDIO_CLAUDE_CODE_ROUTER_AVAILABLE


def musistudio_claude_code_router_memory_add(text: str, namespace: str = "musistudio_claude_code_router") -> str:
    """Store a note in the OKTIMAS memory layer under the claude-code-router namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def musistudio_claude_code_router_memory_search(query: str, namespace: str = "musistudio_claude_code_router", k: int = 3) -> list:
    """Search OKTIMAS memory for claude-code-router notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def musistudio_claude_code_router_get_info() -> dict:
    """Return claude-code-router integration info for discovery/registry."""
    return {
        "name": "claude-code-router",
        "repo": "https://github.com/musistudio/claude-code-router",
        "license": "MIT",
        "kind": "adapter",
        "available": _MUSISTUDIO_CLAUDE_CODE_ROUTER_AVAILABLE,
        "load_error": _MUSISTUDIO_CLAUDE_CODE_ROUTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_musistudio_claude_code_router_available",
            "musistudio_claude_code_router_memory_add",
            "musistudio_claude_code_router_memory_search",
        ],
    }


__all__ = [
    "is_musistudio_claude_code_router_available",
    "musistudio_claude_code_router_memory_add",
    "musistudio_claude_code_router_memory_search",
    "musistudio_claude_code_router_get_info",
]

if _MUSISTUDIO_CLAUDE_CODE_ROUTER_AVAILABLE:
    _logger.info("claude-code-router adapter configured")
else:
    _logger.debug("claude-code-router adapter not configured")
