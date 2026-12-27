"""claude-code-ultimate-guide integration for OKTIMAS.

claude-code-ultimate-guide (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FlorianBruniaux/claude-code-ultimate-guide

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_CODE_ULTIMATE_GUIDE_URL',)
_CLAUDE_CODE_ULTIMATE_GUIDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_CODE_ULTIMATE_GUIDE_ENDPOINT = _val
        break
_CLAUDE_CODE_ULTIMATE_GUIDE_AVAILABLE = bool(_CLAUDE_CODE_ULTIMATE_GUIDE_ENDPOINT)
_CLAUDE_CODE_ULTIMATE_GUIDE_IMPORT_ERROR = None if _CLAUDE_CODE_ULTIMATE_GUIDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claude-code-ultimate-guide adapter"
)


_logger = logging.getLogger("oktimas.claude_code_ultimate_guide")


def is_claude_code_ultimate_guide_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_CODE_ULTIMATE_GUIDE_AVAILABLE


def claude_code_ultimate_guide_memory_add(text: str, namespace: str = "claude_code_ultimate_guide") -> str:
    """Store a note in the OKTIMAS memory layer under the claude-code-ultimate-guide namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_code_ultimate_guide_memory_search(query: str, namespace: str = "claude_code_ultimate_guide", k: int = 3) -> list:
    """Search OKTIMAS memory for claude-code-ultimate-guide notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_code_ultimate_guide_get_info() -> dict:
    """Return claude-code-ultimate-guide integration info for discovery/registry."""
    return {
        "name": "claude-code-ultimate-guide",
        "repo": "https://github.com/FlorianBruniaux/claude-code-ultimate-guide",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_CODE_ULTIMATE_GUIDE_AVAILABLE,
        "load_error": _CLAUDE_CODE_ULTIMATE_GUIDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_code_ultimate_guide_available",
            "claude_code_ultimate_guide_memory_add",
            "claude_code_ultimate_guide_memory_search",
        ],
    }


__all__ = [
    "is_claude_code_ultimate_guide_available",
    "claude_code_ultimate_guide_memory_add",
    "claude_code_ultimate_guide_memory_search",
    "claude_code_ultimate_guide_get_info",
]

if _CLAUDE_CODE_ULTIMATE_GUIDE_AVAILABLE:
    _logger.info("claude-code-ultimate-guide adapter configured")
else:
    _logger.debug("claude-code-ultimate-guide adapter not configured")
