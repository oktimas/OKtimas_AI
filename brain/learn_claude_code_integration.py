"""learn-claude-code integration for OKTIMAS.

learn-claude-code (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shareai-lab/learn-claude-code

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEARN_CLAUDE_CODE_URL',)
_LEARN_CLAUDE_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEARN_CLAUDE_CODE_ENDPOINT = _val
        break
_LEARN_CLAUDE_CODE_AVAILABLE = bool(_LEARN_CLAUDE_CODE_ENDPOINT)
_LEARN_CLAUDE_CODE_IMPORT_ERROR = None if _LEARN_CLAUDE_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the learn-claude-code adapter"
)


_logger = logging.getLogger("oktimas.learn_claude_code")


def is_learn_claude_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEARN_CLAUDE_CODE_AVAILABLE


def learn_claude_code_memory_add(text: str, namespace: str = "learn_claude_code") -> str:
    """Store a note in the OKTIMAS memory layer under the learn-claude-code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def learn_claude_code_memory_search(query: str, namespace: str = "learn_claude_code", k: int = 3) -> list:
    """Search OKTIMAS memory for learn-claude-code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def learn_claude_code_get_info() -> dict:
    """Return learn-claude-code integration info for discovery/registry."""
    return {
        "name": "learn-claude-code",
        "repo": "https://github.com/shareai-lab/learn-claude-code",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEARN_CLAUDE_CODE_AVAILABLE,
        "load_error": _LEARN_CLAUDE_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_learn_claude_code_available",
            "learn_claude_code_memory_add",
            "learn_claude_code_memory_search",
        ],
    }


__all__ = [
    "is_learn_claude_code_available",
    "learn_claude_code_memory_add",
    "learn_claude_code_memory_search",
    "learn_claude_code_get_info",
]

if _LEARN_CLAUDE_CODE_AVAILABLE:
    _logger.info("learn-claude-code adapter configured")
else:
    _logger.debug("learn-claude-code adapter not configured")
