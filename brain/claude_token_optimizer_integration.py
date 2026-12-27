"""claude-token-optimizer integration for OKTIMAS.

claude-token-optimizer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nadimtuhin/claude-token-optimizer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_TOKEN_OPTIMIZER_URL',)
_CLAUDE_TOKEN_OPTIMIZER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_TOKEN_OPTIMIZER_ENDPOINT = _val
        break
_CLAUDE_TOKEN_OPTIMIZER_AVAILABLE = bool(_CLAUDE_TOKEN_OPTIMIZER_ENDPOINT)
_CLAUDE_TOKEN_OPTIMIZER_IMPORT_ERROR = None if _CLAUDE_TOKEN_OPTIMIZER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claude-token-optimizer adapter"
)


_logger = logging.getLogger("oktimas.claude_token_optimizer")


def is_claude_token_optimizer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_TOKEN_OPTIMIZER_AVAILABLE


def claude_token_optimizer_memory_add(text: str, namespace: str = "claude_token_optimizer") -> str:
    """Store a note in the OKTIMAS memory layer under the claude-token-optimizer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_token_optimizer_memory_search(query: str, namespace: str = "claude_token_optimizer", k: int = 3) -> list:
    """Search OKTIMAS memory for claude-token-optimizer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_token_optimizer_get_info() -> dict:
    """Return claude-token-optimizer integration info for discovery/registry."""
    return {
        "name": "claude-token-optimizer",
        "repo": "https://github.com/nadimtuhin/claude-token-optimizer",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_TOKEN_OPTIMIZER_AVAILABLE,
        "load_error": _CLAUDE_TOKEN_OPTIMIZER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_token_optimizer_available",
            "claude_token_optimizer_memory_add",
            "claude_token_optimizer_memory_search",
        ],
    }


__all__ = [
    "is_claude_token_optimizer_available",
    "claude_token_optimizer_memory_add",
    "claude_token_optimizer_memory_search",
    "claude_token_optimizer_get_info",
]

if _CLAUDE_TOKEN_OPTIMIZER_AVAILABLE:
    _logger.info("claude-token-optimizer adapter configured")
else:
    _logger.debug("claude-token-optimizer adapter not configured")
